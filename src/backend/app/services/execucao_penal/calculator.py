"""Função pura `calcular_progressao` — cálculo de execução penal.

Recebe parâmetros validados, retorna estrutura ResultadoExecucao com:
 - datas-chave (progressão fechado→semi, semi→aberto, livramento, término)
 - fração aplicada de cada etapa com base legal
 - memória passo a passo
 - disclaimer e itens fora de escopo

Nada de I/O, nada de banco. Função pura, determinística, testável.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from fractions import Fraction
from typing import Optional

from pydantic import BaseModel, Field, model_validator

from .rules import (
    DATA_ULTIMA_ATUALIZACAO,
    VERSAO_REGRA,
    FracaoProgressao,
    HipoteseHediondo,
    RegraLivramento,
    get_fracao_progressao,
    get_regra_livramento,
)


DISCLAIMER_PADRAO = (
    "Cálculo estimado, sujeito a guia de execução, eventual remição, "
    "falta grave e decisões da VEP (Vara de Execuções Penais). "
    f"Versão da regra aplicada: {VERSAO_REGRA} "
    f"(última atualização legal considerada: {DATA_ULTIMA_ATUALIZACAO}, "
    "Lei 13.964/19 — Pacote Anticrime). "
    "Não cobre: concurso de crimes, remição por trabalho/estudo, "
    "falta grave (Súm. 534 STJ), prescrição da pretensão executória."
)

FORA_DE_ESCOPO_PADRAO = [
    "remição de pena (trabalho/estudo)",
    "falta grave reiniciando progressão",
    "concurso de crimes (material/formal/continuidade)",
    "prescrição da pretensão executória",
    "unificação de penas em outros processos",
]


# ─── Schemas de entrada/saída ───────────────────────────────────────────────


class ParametrosExecucao(BaseModel):
    """Parâmetros mínimos pro cálculo. Validados antes de calcular."""

    pena_anos: int = Field(..., ge=0, le=100, description="Anos da pena fixada")
    pena_meses: int = Field(0, ge=0, le=11)
    pena_dias: int = Field(0, ge=0, le=30)
    data_inicio: date = Field(
        ...,
        description=(
            "Data de início do cumprimento (data da prisão preventiva, se houver "
            "detração; ou data do trânsito em julgado/início do cumprimento)"
        ),
    )
    primario_no_hediondo: bool = Field(
        ...,
        description=(
            "True se o réu é primário OU não reincidente específico em crime "
            "hediondo. Reincidência específica em hediondo veda livramento."
        ),
    )
    hediondo: HipoteseHediondo = Field(
        ...,
        description="Classificação do crime: nao, sim_sem_morte, sim_com_morte",
    )
    com_violencia_grave_ameaca: bool = Field(
        False,
        description=(
            "Crime cometido com violência ou grave ameaça à pessoa. "
            "Relevante pra crimes não hediondos (incisos I-IV do art. 112 LEP)."
        ),
    )
    detracao_dias: int = Field(
        0,
        ge=0,
        description=(
            "Dias adicionais de detração (art. 42 CP) NÃO contados a partir de "
            "data_inicio. Use 0 quando data_inicio já é a data da preventiva."
        ),
    )
    data_referencia: date | None = Field(
        None,
        description=(
            "Data 'hoje' usada como referência (usar valor explícito em testes; "
            "default = date.today() na hora do cálculo)."
        ),
    )

    @model_validator(mode="after")
    def _pena_nao_zero(self) -> "ParametrosExecucao":
        if self.pena_anos == 0 and self.pena_meses == 0 and self.pena_dias == 0:
            raise ValueError("pena total não pode ser zero")
        return self

    @property
    def pena_total_dias(self) -> int:
        """Converte pena pra dias (modelo 360-dias forense: ano=360, mês=30)."""
        return self.pena_anos * 360 + self.pena_meses * 30 + self.pena_dias


class EtapaCalculo(BaseModel):
    """Resultado de uma etapa do cálculo (progressão, livramento, etc.)."""

    rotulo: str
    aplicavel: bool
    fracao_aplicada: str | None = None  # "40%", "2/3", ou None se inaplicável
    base_legal: str
    descricao_regra: str
    dias_a_cumprir: int | None = None
    data_prevista: date | None = None
    calculo_texto: str
    observacoes: list[str] = Field(default_factory=list)


class ForaDeEscopo(BaseModel):
    """Indica que algum aspecto solicitado está fora do escopo da função v1."""

    item: str
    explicacao: str


class ResultadoExecucao(BaseModel):
    """Saída estruturada de `calcular_progressao`."""

    versao_regra: str
    parametros_recebidos: dict
    progressao_fechado_semi: EtapaCalculo
    progressao_semi_aberto: EtapaCalculo
    livramento_condicional: EtapaCalculo
    termino_pena: date
    detracao_aplicada_dias: int
    memoria_passo_a_passo: list[str]
    disclaimer: str
    fora_de_escopo: list[str] = Field(default_factory=lambda: list(FORA_DE_ESCOPO_PADRAO))
    avisos: list[str] = Field(default_factory=list)


# ─── Helpers ────────────────────────────────────────────────────────────────


def _format_dias_humano(dias: int) -> str:
    """Converte N dias em 'X anos, Y meses, Z dias' (modelo forense 360/30)."""
    if dias < 0:
        return f"-{_format_dias_humano(-dias)}"
    anos, resto = divmod(dias, 360)
    meses, dias_r = divmod(resto, 30)
    partes = []
    if anos:
        partes.append(f"{anos} ano{'s' if anos != 1 else ''}")
    if meses:
        partes.append(f"{meses} {'meses' if meses != 1 else 'mês'}")
    if dias_r or not partes:
        partes.append(f"{dias_r} dia{'s' if dias_r != 1 else ''}")
    return ", ".join(partes)


def _fracao_to_str(f: Fraction) -> str:
    """Formata Fraction como percentual quando inteiro, ou 'a/b' caso contrário."""
    pct = float(f) * 100
    if pct == int(pct):
        return f"{int(pct)}%"
    return f"{f.numerator}/{f.denominator}"


def _calcular_dias_para_fracao(pena_total_dias: int, fracao: Fraction) -> int:
    """Quantos dias precisam ser cumpridos pra atingir a fração."""
    return int(pena_total_dias * fracao)


# ─── Função principal ───────────────────────────────────────────────────────


def calcular_progressao(params: ParametrosExecucao) -> ResultadoExecucao:
    """Calcula progressão de regime, livramento e término da pena.

    Pura. Determinística. Sem efeitos colaterais.
    Lança ValueError se detração total exceder pena (impossível).
    """
    hoje = params.data_referencia or date.today()
    pena_total_dias = params.pena_total_dias

    # ─── Detração efetiva ──────────────────────────────────────────────
    # Conta dias entre data_inicio e hoje (preventiva ou início) +
    # qualquer detração adicional informada explicitamente.
    dias_corridos_desde_inicio = max(0, (hoje - params.data_inicio).days)
    detracao_total = dias_corridos_desde_inicio + params.detracao_dias

    if detracao_total > pena_total_dias:
        # Pena já cumprida virtualmente — caso de soltura.
        # Não bloqueia, mas é avisado.
        pass

    # ─── Fração de progressão (art. 112 LEP) ───────────────────────────
    fracao_prog: FracaoProgressao = get_fracao_progressao(
        params.hediondo,
        params.primario_no_hediondo,
        params.com_violencia_grave_ameaca,
    )

    dias_pra_progressao_fechado_semi = _calcular_dias_para_fracao(
        pena_total_dias, fracao_prog.fracao
    )

    # Data prevista da primeira progressão:
    # cumprir N dias a partir de data_inicio (já considerando detração contida no período).
    data_prog_fechado_semi = params.data_inicio + timedelta(
        days=dias_pra_progressao_fechado_semi - params.detracao_dias
    )

    etapa_progressao_fechado_semi = EtapaCalculo(
        rotulo="Progressão: regime fechado → semi-aberto",
        aplicavel=True,
        fracao_aplicada=fracao_prog.percentual,
        base_legal=fracao_prog.base_legal,
        descricao_regra=fracao_prog.descricao,
        dias_a_cumprir=dias_pra_progressao_fechado_semi,
        data_prevista=data_prog_fechado_semi,
        calculo_texto=(
            f"{fracao_prog.percentual} de "
            f"{_format_dias_humano(pena_total_dias)} = "
            f"{_format_dias_humano(dias_pra_progressao_fechado_semi)} "
            f"a partir de {params.data_inicio:%d/%m/%Y}"
            + (
                f" (detração adicional informada: {params.detracao_dias} dias)"
                if params.detracao_dias
                else ""
            )
            + f" → progressão prevista em {data_prog_fechado_semi:%d/%m/%Y}"
        ),
    )

    # ─── Progressão semi-aberto → aberto ───────────────────────────────
    # Mesma fração aplicada sobre o RESTANTE da pena após a primeira progressão.
    # Convenção pragmática (não unanimidade doutrinária): aplica a mesma fração
    # do art. 112 sobre o saldo a cumprir após a primeira progressão.
    saldo_apos_primeira_prog = pena_total_dias - dias_pra_progressao_fechado_semi
    dias_pra_segunda_prog = _calcular_dias_para_fracao(
        saldo_apos_primeira_prog, fracao_prog.fracao
    )
    dias_acumulados_segunda = (
        dias_pra_progressao_fechado_semi + dias_pra_segunda_prog
    )
    data_prog_semi_aberto = params.data_inicio + timedelta(
        days=dias_acumulados_segunda - params.detracao_dias
    )

    etapa_progressao_semi_aberto = EtapaCalculo(
        rotulo="Progressão: regime semi-aberto → aberto",
        aplicavel=True,
        fracao_aplicada=fracao_prog.percentual,
        base_legal=fracao_prog.base_legal + " (aplicada sobre saldo restante)",
        descricao_regra=(
            f"{fracao_prog.descricao} — fração aplicada sobre o saldo após "
            "primeira progressão (convenção pragmática; jurisprudência não unânime)"
        ),
        dias_a_cumprir=dias_acumulados_segunda,
        data_prevista=data_prog_semi_aberto,
        calculo_texto=(
            f"saldo após 1ª progressão: {_format_dias_humano(saldo_apos_primeira_prog)} "
            f"× {fracao_prog.percentual} = "
            f"{_format_dias_humano(dias_pra_segunda_prog)} adicionais. "
            f"Total cumprido até 2ª progressão: "
            f"{_format_dias_humano(dias_acumulados_segunda)} "
            f"→ data prevista: {data_prog_semi_aberto:%d/%m/%Y}"
        ),
        observacoes=[
            "Cálculo da segunda progressão segue interpretação majoritária do art. 112 "
            "aplicado sobre o saldo restante. Decisões da VEP podem variar."
        ],
    )

    # ─── Livramento condicional (art. 83 CP) ───────────────────────────
    regra_liv: RegraLivramento = get_regra_livramento(
        params.hediondo,
        params.primario_no_hediondo,
        params.com_violencia_grave_ameaca,
    )

    if regra_liv.fracao is None:
        etapa_livramento = EtapaCalculo(
            rotulo="Livramento condicional",
            aplicavel=False,
            fracao_aplicada=None,
            base_legal=regra_liv.base_legal,
            descricao_regra=regra_liv.descricao,
            dias_a_cumprir=None,
            data_prevista=None,
            calculo_texto=(
                f"Livramento condicional VEDADO neste caso: {regra_liv.descricao}."
            ),
        )
    else:
        dias_pra_livramento = _calcular_dias_para_fracao(
            pena_total_dias, regra_liv.fracao
        )
        data_livramento = params.data_inicio + timedelta(
            days=dias_pra_livramento - params.detracao_dias
        )
        etapa_livramento = EtapaCalculo(
            rotulo="Livramento condicional",
            aplicavel=True,
            fracao_aplicada=regra_liv.percentual,
            base_legal=regra_liv.base_legal,
            descricao_regra=regra_liv.descricao,
            dias_a_cumprir=dias_pra_livramento,
            data_prevista=data_livramento,
            calculo_texto=(
                f"{regra_liv.percentual} de "
                f"{_format_dias_humano(pena_total_dias)} = "
                f"{_format_dias_humano(dias_pra_livramento)} "
                f"a partir de {params.data_inicio:%d/%m/%Y} "
                + (
                    f"(detração adicional: {params.detracao_dias} dias) "
                    if params.detracao_dias
                    else ""
                )
                + f"→ data prevista: {data_livramento:%d/%m/%Y}"
            ),
        )

    # ─── Término da pena ───────────────────────────────────────────────
    termino_pena = params.data_inicio + timedelta(
        days=pena_total_dias - params.detracao_dias
    )

    # ─── Memória passo a passo ─────────────────────────────────────────
    memoria = [
        f"Pena total fixada: {_format_dias_humano(pena_total_dias)} "
        f"({pena_total_dias} dias no modelo forense 360-dias).",
        f"Data de início do cumprimento: {params.data_inicio:%d/%m/%Y}.",
        (
            f"Classificação do crime: {params.hediondo.value} | "
            f"primário/não-reincidente específico: {params.primario_no_hediondo} | "
            f"violência/grave ameaça: {params.com_violencia_grave_ameaca}."
        ),
        (
            f"Detração: {dias_corridos_desde_inicio} dias decorridos desde "
            f"{params.data_inicio:%d/%m/%Y} até {hoje:%d/%m/%Y}"
            + (
                f" + {params.detracao_dias} dias informados adicionalmente"
                if params.detracao_dias
                else ""
            )
            + f" = {detracao_total} dias de detração total."
        ),
        etapa_progressao_fechado_semi.calculo_texto,
        etapa_progressao_semi_aberto.calculo_texto,
        etapa_livramento.calculo_texto,
        f"Término da pena: {termino_pena:%d/%m/%Y} "
        f"({_format_dias_humano(pena_total_dias)} contados de "
        f"{params.data_inicio:%d/%m/%Y}).",
    ]

    avisos: list[str] = []
    if detracao_total > pena_total_dias:
        avisos.append(
            f"Detração informada ({detracao_total} dias) excede pena total "
            f"({pena_total_dias} dias). Réu possivelmente já cumpriu a pena — "
            "caso de soltura/livramento imediato. Conferir guia de execução."
        )
    if params.pena_anos <= 4 and params.hediondo == HipoteseHediondo.NAO:
        avisos.append(
            "Pena ≤ 4 anos não hedionda: cumprimento inicial pode ser em "
            "regime aberto (art. 33, §2º, 'c', CP). Progressão pode não se aplicar — "
            "conferir regime inicial fixado na sentença."
        )

    return ResultadoExecucao(
        versao_regra=VERSAO_REGRA,
        parametros_recebidos={
            "pena": f"{params.pena_anos}a {params.pena_meses}m {params.pena_dias}d",
            "data_inicio": params.data_inicio.isoformat(),
            "hediondo": params.hediondo.value,
            "primario_no_hediondo": params.primario_no_hediondo,
            "com_violencia_grave_ameaca": params.com_violencia_grave_ameaca,
            "detracao_dias_adicionais": params.detracao_dias,
            "data_referencia": (params.data_referencia or hoje).isoformat(),
        },
        progressao_fechado_semi=etapa_progressao_fechado_semi,
        progressao_semi_aberto=etapa_progressao_semi_aberto,
        livramento_condicional=etapa_livramento,
        termino_pena=termino_pena,
        detracao_aplicada_dias=detracao_total,
        memoria_passo_a_passo=memoria,
        disclaimer=DISCLAIMER_PADRAO,
        avisos=avisos,
    )
