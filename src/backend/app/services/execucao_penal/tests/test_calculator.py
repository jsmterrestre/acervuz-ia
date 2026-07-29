"""Suite de testes da calculadora de execução penal.

ATENÇÃO: gabaritos foram calculados pela própria lei codificada nas tabelas.
Validação por criminalista real ainda pendente. Marcado como provisório.

Cobertura:
  - 4 incisos do art. 112 LEP pra não-hediondo (16/20/25/30%)
  - Hediondo sem morte (40/60%) e com morte (50/70%)
  - Livramento condicional: 1/3 / 1/2 / 2/3 / VEDADO
  - Detração (art. 42 CP)
  - Edge cases: pena ≤ 4 anos, detração total
"""

from __future__ import annotations

from datetime import date
from fractions import Fraction

import pytest

from app.services.execucao_penal import (
    HipoteseHediondo,
    ParametrosExecucao,
    calcular_progressao,
)


REF = date(2026, 5, 15)  # data de referência fixa


def _build(
    *,
    anos: int = 8,
    meses: int = 0,
    dias: int = 0,
    inicio: date = date(2024, 1, 1),
    primario: bool = True,
    hediondo: HipoteseHediondo = HipoteseHediondo.NAO,
    violencia: bool = False,
    detracao: int = 0,
    ref: date = REF,
) -> ParametrosExecucao:
    return ParametrosExecucao(
        pena_anos=anos,
        pena_meses=meses,
        pena_dias=dias,
        data_inicio=inicio,
        primario_no_hediondo=primario,
        hediondo=hediondo,
        com_violencia_grave_ameaca=violencia,
        detracao_dias=detracao,
        data_referencia=ref,
    )


# ═════════════════════════════════════════════════════════════════════════════
# Grupo 1 — Não hediondo: 4 incisos do art. 112 LEP
# ═════════════════════════════════════════════════════════════════════════════


def test_inciso_I_primario_sem_violencia_16pct():
    """Pena 5 anos furto qualificado primário sem violência → 16%."""
    r = calcular_progressao(_build(anos=5, primario=True, violencia=False))
    assert r.progressao_fechado_semi.fracao_aplicada == "16%"
    assert "art. 112, I" in r.progressao_fechado_semi.base_legal
    # 16% de 5 anos = 0.8 ano = 288 dias (modelo 360)
    assert r.progressao_fechado_semi.dias_a_cumprir == 288


def test_inciso_II_primario_com_violencia_25pct():
    """Pena 6 anos roubo primário → 25%."""
    r = calcular_progressao(_build(anos=6, primario=True, violencia=True))
    assert r.progressao_fechado_semi.fracao_aplicada == "25%"
    assert "art. 112, II" in r.progressao_fechado_semi.base_legal
    assert r.progressao_fechado_semi.dias_a_cumprir == 540  # 25% × 6×360


def test_inciso_III_reincidente_sem_violencia_20pct():
    """Pena 4 anos estelionato reincidente → 20%."""
    r = calcular_progressao(_build(anos=4, primario=False, violencia=False))
    assert r.progressao_fechado_semi.fracao_aplicada == "20%"
    assert "art. 112, III" in r.progressao_fechado_semi.base_legal
    assert r.progressao_fechado_semi.dias_a_cumprir == 288  # 20% × 4×360


def test_inciso_IV_reincidente_com_violencia_30pct():
    """Pena 8 anos roubo reincidente → 30%."""
    r = calcular_progressao(_build(anos=8, primario=False, violencia=True))
    assert r.progressao_fechado_semi.fracao_aplicada == "30%"
    assert "art. 112, IV" in r.progressao_fechado_semi.base_legal
    assert r.progressao_fechado_semi.dias_a_cumprir == 864  # 30% × 8×360


# ═════════════════════════════════════════════════════════════════════════════
# Grupo 2 — Hediondo sem resultado morte
# ═════════════════════════════════════════════════════════════════════════════


def test_hediondo_sem_morte_primario_40pct():
    """Tráfico simples primário (P11 Bruno Cardoso) → 40%."""
    r = calcular_progressao(
        _build(anos=8, primario=True, hediondo=HipoteseHediondo.SIM_SEM_MORTE)
    )
    assert r.progressao_fechado_semi.fracao_aplicada == "40%"
    assert "art. 112, V" in r.progressao_fechado_semi.base_legal
    assert r.progressao_fechado_semi.dias_a_cumprir == 1152  # 40% × 8×360


def test_hediondo_sem_morte_reincidente_especifico_60pct():
    """Tráfico reincidente específico → 60%."""
    r = calcular_progressao(
        _build(anos=10, primario=False, hediondo=HipoteseHediondo.SIM_SEM_MORTE)
    )
    assert r.progressao_fechado_semi.fracao_aplicada == "60%"
    assert "art. 112, VII" in r.progressao_fechado_semi.base_legal
    assert r.progressao_fechado_semi.dias_a_cumprir == 2160  # 60% × 10×360


# ═════════════════════════════════════════════════════════════════════════════
# Grupo 3 — Hediondo com resultado morte
# ═════════════════════════════════════════════════════════════════════════════


def test_hediondo_com_morte_primario_50pct():
    """Latrocínio primário → 50%."""
    r = calcular_progressao(
        _build(anos=20, primario=True, hediondo=HipoteseHediondo.SIM_COM_MORTE)
    )
    assert r.progressao_fechado_semi.fracao_aplicada == "50%"
    assert "art. 112, VI" in r.progressao_fechado_semi.base_legal
    assert r.progressao_fechado_semi.dias_a_cumprir == 3600  # 50% × 20×360


def test_hediondo_com_morte_reincidente_especifico_70pct():
    """Homicídio qualificado reincidente específico → 70%."""
    r = calcular_progressao(
        _build(anos=25, primario=False, hediondo=HipoteseHediondo.SIM_COM_MORTE)
    )
    assert r.progressao_fechado_semi.fracao_aplicada == "70%"
    assert "art. 112, VIII" in r.progressao_fechado_semi.base_legal
    assert r.progressao_fechado_semi.dias_a_cumprir == 6300  # 70% × 25×360


# ═════════════════════════════════════════════════════════════════════════════
# Grupo 4 — Livramento condicional (art. 83 CP)
# ═════════════════════════════════════════════════════════════════════════════


def test_livramento_nao_hediondo_primario_1terco():
    r = calcular_progressao(_build(anos=6, primario=True))
    assert r.livramento_condicional.aplicavel is True
    # 1/3 = 33.33%
    assert "33" in r.livramento_condicional.fracao_aplicada
    assert "art. 83, I" in r.livramento_condicional.base_legal
    assert r.livramento_condicional.dias_a_cumprir == 720  # 1/3 × 6×360


def test_livramento_reincidente_meia():
    r = calcular_progressao(_build(anos=6, primario=False))
    assert r.livramento_condicional.aplicavel is True
    assert r.livramento_condicional.fracao_aplicada == "50%"
    assert "art. 83, II" in r.livramento_condicional.base_legal
    assert r.livramento_condicional.dias_a_cumprir == 1080  # 1/2 × 6×360


def test_livramento_hediondo_primario_2tercos():
    r = calcular_progressao(
        _build(anos=8, primario=True, hediondo=HipoteseHediondo.SIM_SEM_MORTE)
    )
    assert r.livramento_condicional.aplicavel is True
    assert "66" in r.livramento_condicional.fracao_aplicada
    assert "art. 83, V" in r.livramento_condicional.base_legal
    assert r.livramento_condicional.dias_a_cumprir == 1920  # 2/3 × 8×360


def test_livramento_hediondo_reincidente_especifico_vedado():
    r = calcular_progressao(
        _build(anos=8, primario=False, hediondo=HipoteseHediondo.SIM_SEM_MORTE)
    )
    assert r.livramento_condicional.aplicavel is False
    assert r.livramento_condicional.fracao_aplicada is None
    assert r.livramento_condicional.data_prevista is None
    assert "vedado" in r.livramento_condicional.descricao_regra.lower()


def test_livramento_hediondo_com_morte_sempre_vedado():
    r = calcular_progressao(
        _build(anos=20, primario=True, hediondo=HipoteseHediondo.SIM_COM_MORTE)
    )
    assert r.livramento_condicional.aplicavel is False
    assert r.livramento_condicional.fracao_aplicada is None


def test_livramento_hediondo_com_morte_reincidente_vedado():
    r = calcular_progressao(
        _build(anos=25, primario=False, hediondo=HipoteseHediondo.SIM_COM_MORTE)
    )
    assert r.livramento_condicional.aplicavel is False


# ═════════════════════════════════════════════════════════════════════════════
# Grupo 5 — Detração (art. 42 CP)
# ═════════════════════════════════════════════════════════════════════════════


def test_detracao_via_data_inicio_no_passado():
    """Réu preso preventivamente — data_inicio no passado já gera detração."""
    inicio = date(2024, 3, 14)
    r = calcular_progressao(
        _build(
            anos=8,
            inicio=inicio,
            primario=True,
            hediondo=HipoteseHediondo.SIM_SEM_MORTE,
            ref=date(2026, 5, 15),
        )
    )
    # Detração = dias entre inicio e ref
    expected_detracao = (date(2026, 5, 15) - inicio).days
    assert r.detracao_aplicada_dias == expected_detracao


def test_detracao_adicional_explicita_antecipa_progressao():
    """Detração adicional informada antecipa data prevista."""
    inicio = date(2024, 1, 1)
    r_sem = calcular_progressao(_build(anos=10, inicio=inicio, detracao=0))
    r_com = calcular_progressao(_build(anos=10, inicio=inicio, detracao=100))
    delta = (r_sem.progressao_fechado_semi.data_prevista - r_com.progressao_fechado_semi.data_prevista).days
    assert delta == 100


def test_detracao_excede_pena_avisa():
    """Detração > pena total: aviso de soltura."""
    r = calcular_progressao(
        _build(anos=1, inicio=date(2020, 1, 1), ref=date(2026, 5, 15))
    )
    assert any("excede pena total" in a or "soltura" in a for a in r.avisos)


# ═════════════════════════════════════════════════════════════════════════════
# Grupo 6 — Edge cases
# ═════════════════════════════════════════════════════════════════════════════


def test_pena_baixa_nao_hedionda_avisa_regime_aberto():
    """Pena ≤ 4 anos não hedionda: aviso sobre regime inicial aberto."""
    r = calcular_progressao(_build(anos=3, hediondo=HipoteseHediondo.NAO))
    assert any("art. 33" in a or "regime aberto" in a for a in r.avisos)


def test_pena_zero_rejeitada():
    with pytest.raises(ValueError, match="zero"):
        ParametrosExecucao(
            pena_anos=0,
            pena_meses=0,
            pena_dias=0,
            data_inicio=date(2024, 1, 1),
            primario_no_hediondo=True,
            hediondo=HipoteseHediondo.NAO,
        )


def test_pena_meses_dias_compoem_total():
    """Pena 0a 6m 0d = 180 dias no modelo forense."""
    r = calcular_progressao(
        _build(anos=0, meses=6, dias=0, primario=True, hediondo=HipoteseHediondo.NAO)
    )
    # 16% × 180 = 28.8 → 28 dias (int)
    assert r.progressao_fechado_semi.dias_a_cumprir == 28


def test_termino_pena_consistente():
    """Término = data_inicio + pena_total - detração_adicional."""
    inicio = date(2024, 3, 14)
    r = calcular_progressao(
        _build(anos=8, inicio=inicio, primario=True, hediondo=HipoteseHediondo.SIM_SEM_MORTE)
    )
    # 8 anos no modelo 360 = 2880 dias
    expected = date(2024, 3, 14)  # vai ser inicio + timedelta(2880)
    from datetime import timedelta
    expected = inicio + timedelta(days=2880)
    assert r.termino_pena == expected


# ═════════════════════════════════════════════════════════════════════════════
# Grupo 7 — Estrutura da saída
# ═════════════════════════════════════════════════════════════════════════════


def test_resultado_traz_versao_regra():
    r = calcular_progressao(_build())
    assert r.versao_regra.startswith("art_112_LEP")


def test_resultado_traz_disclaimer():
    r = calcular_progressao(_build())
    assert "Lei 13.964" in r.disclaimer
    assert "remição" in r.disclaimer.lower()


def test_resultado_traz_fora_de_escopo():
    r = calcular_progressao(_build())
    assert any("remição" in f for f in r.fora_de_escopo)
    assert any("concurso" in f for f in r.fora_de_escopo)
    assert any("prescrição" in f for f in r.fora_de_escopo)


def test_resultado_memoria_passo_a_passo_nao_vazia():
    r = calcular_progressao(_build())
    assert len(r.memoria_passo_a_passo) >= 5


def test_resultado_parametros_recebidos_serializaveis():
    r = calcular_progressao(_build())
    import json
    json.dumps(r.parametros_recebidos)  # não pode lançar


# ═════════════════════════════════════════════════════════════════════════════
# Grupo 8 — Casos do acervo Almeida & Prado (P11–P17)
# ═════════════════════════════════════════════════════════════════════════════


def test_P11_bruno_cardoso_trafico_simples():
    """P11: tráfico simples, 8 anos, primário, preso 14/03/2024.
    Hediondo sem morte (Lei 8.072/90 art. 1º) → 40% progressão + 2/3 livramento.
    """
    r = calcular_progressao(
        _build(
            anos=8,
            inicio=date(2024, 3, 14),
            primario=True,
            hediondo=HipoteseHediondo.SIM_SEM_MORTE,
        )
    )
    assert r.progressao_fechado_semi.fracao_aplicada == "40%"
    assert r.livramento_condicional.aplicavel is True
    assert r.termino_pena.year in (2032,)  # 14/03/2024 + 8a(360d) ≈ fev/2032
