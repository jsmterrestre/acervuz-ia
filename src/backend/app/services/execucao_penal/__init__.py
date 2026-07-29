"""Calculadora de execução penal — progressão de regime, livramento condicional, término.

Codifica art. 112 LEP (redação Lei 13.964/19), art. 83 CP, art. 42 CP.
Versão da regra: ver `VERSAO_REGRA` em rules.py.
"""

from .calculator import (
    ResultadoExecucao,
    ParametrosExecucao,
    EtapaCalculo,
    ForaDeEscopo,
    calcular_progressao,
)
from .rules import VERSAO_REGRA, HipoteseHediondo

__all__ = [
    "ResultadoExecucao",
    "ParametrosExecucao",
    "EtapaCalculo",
    "ForaDeEscopo",
    "HipoteseHediondo",
    "calcular_progressao",
    "VERSAO_REGRA",
]
