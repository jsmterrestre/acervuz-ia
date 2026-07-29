"""Tool definitions e dispatch pro LLM (function calling via OpenAI tool use).

Cada tool tem:
 - `definition`: schema OpenAI (function calling)
 - `execute(args: dict) -> dict`: implementação síncrona/pura

A integração com o LLM fica em `llm.py`. Aqui é só o registro de tools
disponíveis pro modelo + tradução de args.
"""

from __future__ import annotations

import logging
from datetime import date
from typing import Any, Callable

from app.services.execucao_penal import (
    HipoteseHediondo,
    ParametrosExecucao,
    calcular_progressao,
)

logger = logging.getLogger(__name__)


# ─── Tool: calcular_progressao_pena ─────────────────────────────────────────

CALCULAR_PROGRESSAO_TOOL_DEFINITION: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "calcular_progressao_pena",
        "description": (
            "Calcula progressão de regime, livramento condicional e término da "
            "pena com base na Lei 13.964/19 (art. 112 LEP, art. 83 CP, art. 42 CP). "
            "USE SEMPRE QUE o usuário pedir cálculo de execução penal, progressão "
            "de regime, livramento ou data de término de pena. NÃO calcule manualmente — "
            "use esta função. Antes de chamar, confirme os 8 parâmetros com o usuário."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "pena_anos": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100,
                    "description": "Anos da pena fixada na sentença",
                },
                "pena_meses": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 11,
                    "description": "Meses adicionais da pena (0-11)",
                },
                "pena_dias": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 30,
                    "description": "Dias adicionais da pena (0-30)",
                },
                "data_inicio": {
                    "type": "string",
                    "format": "date",
                    "description": (
                        "Data de início do cumprimento (ISO YYYY-MM-DD). "
                        "Se houve prisão preventiva e o usuário quer detração "
                        "automática, use a data da preventiva. Caso contrário, "
                        "use a data do início efetivo do cumprimento."
                    ),
                },
                "primario_no_hediondo": {
                    "type": "boolean",
                    "description": (
                        "True se o réu é primário OU não reincidente específico "
                        "em crime hediondo. False só se houve reincidência "
                        "específica em crime hediondo (relevante pra livramento)."
                    ),
                },
                "hediondo": {
                    "type": "string",
                    "enum": ["nao", "sim_sem_morte", "sim_com_morte"],
                    "description": (
                        "Classificação do crime: 'nao' (comum), 'sim_sem_morte' "
                        "(tráfico, estupro, latrocínio tentado, etc.), "
                        "'sim_com_morte' (latrocínio consumado, feminicídio, "
                        "homicídio qualificado, genocídio com morte)."
                    ),
                },
                "com_violencia_grave_ameaca": {
                    "type": "boolean",
                    "description": (
                        "Crime cometido com violência ou grave ameaça à pessoa. "
                        "Relevante pra crimes NÃO hediondos (incisos I-IV do "
                        "art. 112 LEP). Em crimes hediondos, não muda a fração."
                    ),
                },
                "detracao_dias": {
                    "type": "integer",
                    "minimum": 0,
                    "description": (
                        "Dias ADICIONAIS de detração (art. 42 CP) que NÃO estão "
                        "contidos no período entre data_inicio e hoje. Use 0 "
                        "quando data_inicio já é a data da preventiva. Use >0 "
                        "se houve cumprimento em outro processo a ser detraído."
                    ),
                },
                "data_referencia": {
                    "type": "string",
                    "format": "date",
                    "description": (
                        "Data 'hoje' usada como referência pro cálculo de "
                        "detração corrida. Default: data atual. Use só em "
                        "casos de cálculo retroativo (ex: simulação histórica)."
                    ),
                },
            },
            "required": [
                "pena_anos",
                "data_inicio",
                "primario_no_hediondo",
                "hediondo",
            ],
        },
    },
}


def _execute_calcular_progressao(args: dict[str, Any]) -> dict[str, Any]:
    """Executor da tool: traduz args do LLM em ParametrosExecucao e calcula."""

    def _parse_date(s: str | None) -> date | None:
        if not s:
            return None
        return date.fromisoformat(s)

    try:
        params = ParametrosExecucao(
            pena_anos=int(args["pena_anos"]),
            pena_meses=int(args.get("pena_meses", 0)),
            pena_dias=int(args.get("pena_dias", 0)),
            data_inicio=_parse_date(args["data_inicio"]),
            primario_no_hediondo=bool(args["primario_no_hediondo"]),
            hediondo=HipoteseHediondo(args["hediondo"]),
            com_violencia_grave_ameaca=bool(
                args.get("com_violencia_grave_ameaca", False)
            ),
            detracao_dias=int(args.get("detracao_dias", 0)),
            data_referencia=_parse_date(args.get("data_referencia")),
        )
    except (KeyError, ValueError, TypeError) as e:
        logger.warning("calcular_progressao_pena: invalid args: %s", e)
        return {
            "status": "error",
            "error": f"parâmetros inválidos: {e}",
        }

    resultado = calcular_progressao(params)
    payload = resultado.model_dump(mode="json")
    return {
        "status": "ok",
        "tool_name": "calcular_progressao_pena",
        "payload": payload,
    }


# ─── Registry ────────────────────────────────────────────────────────────────

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    CALCULAR_PROGRESSAO_TOOL_DEFINITION,
]


TOOL_EXECUTORS: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
    "calcular_progressao_pena": _execute_calcular_progressao,
}


def execute_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Despacha pra implementação da tool. Retorna dict serializável."""
    executor = TOOL_EXECUTORS.get(name)
    if executor is None:
        logger.warning("tool desconhecida invocada pelo LLM: %s", name)
        return {
            "status": "error",
            "error": f"tool desconhecida: {name}",
        }
    return executor(arguments)
