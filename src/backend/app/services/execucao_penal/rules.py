"""Regras de execução penal codificadas como dados.

Fonte: art. 112 LEP (redação Lei 13.964/19), art. 83 CP, art. 42 CP.
Atualizar este arquivo (bumpando VERSAO_REGRA) quando a lei mudar.
Cálculos antigos continuam reproduzíveis pela versão usada na data.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from fractions import Fraction


VERSAO_REGRA = "art_112_LEP_lei_13964_19__art_83_CP"
DATA_ULTIMA_ATUALIZACAO = "2019-12-24"  # Lei 13.964/19 (Pacote Anticrime)


class HipoteseHediondo(str, Enum):
    """Classificação da hipótese de hediondez do crime."""

    NAO = "nao"
    SIM_SEM_MORTE = "sim_sem_morte"
    SIM_COM_MORTE = "sim_com_morte"


@dataclass(frozen=True)
class FracaoProgressao:
    """Fração de cumprimento de pena pra progressão de regime."""

    fracao: Fraction
    base_legal: str
    descricao: str

    @property
    def percentual(self) -> str:
        pct = float(self.fracao) * 100
        if pct == int(pct):
            return f"{int(pct)}%"
        return f"{pct:.1f}%".rstrip("0").rstrip(".")


# ── art. 112 LEP — frações de progressão de regime ──────────────────────────
# Aplica-se ao primeiro salto (fechado → semi-aberto OU semi-aberto → aberto
# quando começou em regime menos gravoso). Cada inciso traz uma hipótese.
#
# Chave: (hediondo, primario_no_hediondo)
#   primario_no_hediondo = True se primário OU sem reincidência específica
#                           em crime hediondo (relevante só pros casos hediondos)

FRACOES_PROGRESSAO: dict[tuple[HipoteseHediondo, bool, bool], FracaoProgressao] = {
    # ─── Não hediondo ───
    # Chave: (hediondo, primario, com_violencia_grave_ameaca)
    # I — primário, crime cometido SEM violência ou grave ameaça → 16%
    (HipoteseHediondo.NAO, True, False): FracaoProgressao(
        fracao=Fraction(16, 100),
        base_legal="art. 112, I, LEP (Lei 13.964/19)",
        descricao="primário, crime sem violência ou grave ameaça",
    ),
    # II — primário, crime COM violência ou grave ameaça → 25%
    (HipoteseHediondo.NAO, True, True): FracaoProgressao(
        fracao=Fraction(25, 100),
        base_legal="art. 112, II, LEP (Lei 13.964/19)",
        descricao="primário, crime com violência ou grave ameaça",
    ),
    # III — reincidente, crime cometido SEM violência ou grave ameaça → 20%
    (HipoteseHediondo.NAO, False, False): FracaoProgressao(
        fracao=Fraction(20, 100),
        base_legal="art. 112, III, LEP (Lei 13.964/19)",
        descricao="reincidente, crime sem violência ou grave ameaça",
    ),
    # IV — reincidente, crime COM violência ou grave ameaça → 30%
    (HipoteseHediondo.NAO, False, True): FracaoProgressao(
        fracao=Fraction(30, 100),
        base_legal="art. 112, IV, LEP (Lei 13.964/19)",
        descricao="reincidente, crime com violência ou grave ameaça",
    ),
    # ─── Hediondo sem resultado morte ───
    # V — primário (sem reincidência específica em hediondo)
    (HipoteseHediondo.SIM_SEM_MORTE, True, True): FracaoProgressao(
        fracao=Fraction(40, 100),
        base_legal="art. 112, V, LEP (Lei 13.964/19)",
        descricao="hediondo/equiparado, primário (sem reincidência específica em hediondo)",
    ),
    (HipoteseHediondo.SIM_SEM_MORTE, True, False): FracaoProgressao(
        fracao=Fraction(40, 100),
        base_legal="art. 112, V, LEP (Lei 13.964/19)",
        descricao="hediondo/equiparado, primário (sem reincidência específica em hediondo)",
    ),
    # VII — reincidente específico em hediondo
    (HipoteseHediondo.SIM_SEM_MORTE, False, True): FracaoProgressao(
        fracao=Fraction(60, 100),
        base_legal="art. 112, VII, LEP (Lei 13.964/19)",
        descricao="hediondo/equiparado, reincidente específico em hediondo",
    ),
    (HipoteseHediondo.SIM_SEM_MORTE, False, False): FracaoProgressao(
        fracao=Fraction(60, 100),
        base_legal="art. 112, VII, LEP (Lei 13.964/19)",
        descricao="hediondo/equiparado, reincidente específico em hediondo",
    ),
    # ─── Hediondo com resultado morte ───
    # VI — primário, livramento vedado mas progressão permitida em 50%
    (HipoteseHediondo.SIM_COM_MORTE, True, True): FracaoProgressao(
        fracao=Fraction(50, 100),
        base_legal="art. 112, VI, 'a', LEP (Lei 13.964/19)",
        descricao="hediondo com resultado morte, primário",
    ),
    (HipoteseHediondo.SIM_COM_MORTE, True, False): FracaoProgressao(
        fracao=Fraction(50, 100),
        base_legal="art. 112, VI, 'a', LEP (Lei 13.964/19)",
        descricao="hediondo com resultado morte, primário",
    ),
    # VIII — reincidente específico em hediondo com morte: 70%
    (HipoteseHediondo.SIM_COM_MORTE, False, True): FracaoProgressao(
        fracao=Fraction(70, 100),
        base_legal="art. 112, VIII, LEP (Lei 13.964/19)",
        descricao="hediondo com resultado morte, reincidente específico em hediondo",
    ),
    (HipoteseHediondo.SIM_COM_MORTE, False, False): FracaoProgressao(
        fracao=Fraction(70, 100),
        base_legal="art. 112, VIII, LEP (Lei 13.964/19)",
        descricao="hediondo com resultado morte, reincidente específico em hediondo",
    ),
}


@dataclass(frozen=True)
class RegraLivramento:
    """Regra de livramento condicional (art. 83 CP)."""

    fracao: Fraction | None  # None = vedado
    base_legal: str
    descricao: str

    @property
    def percentual(self) -> str:
        if self.fracao is None:
            return "VEDADO"
        pct = float(self.fracao) * 100
        if pct == int(pct):
            return f"{int(pct)}%"
        return f"{pct:.2f}%"


# ── art. 83 CP — livramento condicional ─────────────────────────────────────
# Chave: (hediondo, primario_no_hediondo, com_violencia_grave_ameaca)

REGRAS_LIVRAMENTO: dict[tuple[HipoteseHediondo, bool, bool], RegraLivramento] = {
    # Não hediondo, primário, sem violência: 1/3 (art. 83, I, CP)
    (HipoteseHediondo.NAO, True, False): RegraLivramento(
        fracao=Fraction(1, 3),
        base_legal="art. 83, I, CP",
        descricao="primário, sem violência ou grave ameaça",
    ),
    # Não hediondo, primário, com violência: 1/3 também (art. 83, I)
    (HipoteseHediondo.NAO, True, True): RegraLivramento(
        fracao=Fraction(1, 3),
        base_legal="art. 83, I, CP",
        descricao="primário, com bons antecedentes",
    ),
    # Não hediondo, reincidente em doloso: 1/2 (art. 83, II, CP)
    (HipoteseHediondo.NAO, False, False): RegraLivramento(
        fracao=Fraction(1, 2),
        base_legal="art. 83, II, CP",
        descricao="reincidente em crime doloso",
    ),
    (HipoteseHediondo.NAO, False, True): RegraLivramento(
        fracao=Fraction(1, 2),
        base_legal="art. 83, II, CP",
        descricao="reincidente em crime doloso",
    ),
    # Hediondo sem morte, primário: 2/3 (art. 83, V, CP)
    (HipoteseHediondo.SIM_SEM_MORTE, True, False): RegraLivramento(
        fracao=Fraction(2, 3),
        base_legal="art. 83, V, CP",
        descricao="hediondo/equiparado, não reincidente específico",
    ),
    (HipoteseHediondo.SIM_SEM_MORTE, True, True): RegraLivramento(
        fracao=Fraction(2, 3),
        base_legal="art. 83, V, CP",
        descricao="hediondo/equiparado, não reincidente específico",
    ),
    # Hediondo sem morte, reincidente específico: VEDADO (art. 83, V, parte final)
    (HipoteseHediondo.SIM_SEM_MORTE, False, False): RegraLivramento(
        fracao=None,
        base_legal="art. 83, V, CP (parte final)",
        descricao="reincidente específico em crime hediondo/equiparado — livramento vedado",
    ),
    (HipoteseHediondo.SIM_SEM_MORTE, False, True): RegraLivramento(
        fracao=None,
        base_legal="art. 83, V, CP (parte final)",
        descricao="reincidente específico em crime hediondo/equiparado — livramento vedado",
    ),
    # Hediondo com morte: VEDADO em qualquer hipótese (art. 112, §2º LEP + art. 83 V)
    (HipoteseHediondo.SIM_COM_MORTE, True, False): RegraLivramento(
        fracao=None,
        base_legal="art. 112, §2º, LEP c/c art. 83, V, CP",
        descricao="hediondo com resultado morte — livramento condicional vedado",
    ),
    (HipoteseHediondo.SIM_COM_MORTE, True, True): RegraLivramento(
        fracao=None,
        base_legal="art. 112, §2º, LEP c/c art. 83, V, CP",
        descricao="hediondo com resultado morte — livramento condicional vedado",
    ),
    (HipoteseHediondo.SIM_COM_MORTE, False, False): RegraLivramento(
        fracao=None,
        base_legal="art. 112, §2º, LEP c/c art. 83, V, CP",
        descricao="hediondo com resultado morte, reincidente — livramento vedado",
    ),
    (HipoteseHediondo.SIM_COM_MORTE, False, True): RegraLivramento(
        fracao=None,
        base_legal="art. 112, §2º, LEP c/c art. 83, V, CP",
        descricao="hediondo com resultado morte, reincidente — livramento vedado",
    ),
}


def get_fracao_progressao(
    hediondo: HipoteseHediondo,
    primario_no_hediondo: bool,
    com_violencia_grave_ameaca: bool,
) -> FracaoProgressao:
    """Retorna a fração de progressão pra primeira progressão (regime mais grave → menos grave)."""
    return FRACOES_PROGRESSAO[(hediondo, primario_no_hediondo, com_violencia_grave_ameaca)]


def get_regra_livramento(
    hediondo: HipoteseHediondo,
    primario_no_hediondo: bool,
    com_violencia_grave_ameaca: bool,
) -> RegraLivramento:
    """Retorna a regra de livramento condicional aplicável."""
    return REGRAS_LIVRAMENTO[(hediondo, primario_no_hediondo, com_violencia_grave_ameaca)]
