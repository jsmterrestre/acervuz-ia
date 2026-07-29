"""RAG service - Retrieval-Augmented Generation with anti-hallucination policy."""

import logging
import re
from typing import AsyncGenerator

from app.config import settings
from app.services.opensearch import hybrid_search, fetch_chunks_by_document_ids
from app.services.llm import (
    generate_response,
    generate_response_stream,
    generate_response_with_tools,
    generate_response_with_tools_stream,
)
from app.services.embeddings import get_query_embedding
from app.services.tools import TOOL_DEFINITIONS, execute_tool

logger = logging.getLogger(__name__)

# ── System Prompts ───────────────────────────────────────────────────────────

SYSTEM_PROMPT_JURIDICO = """Você é o assistente jurídico do acervuz.ia. Você responde a dois tipos de pergunta:

(A) PERGUNTAS QUE EXIGEM CÁLCULO DETERMINÍSTICO DE EXECUÇÃO PENAL
   (progressão de regime, livramento condicional, término de pena).
   → USE A TOOL `calcular_progressao_pena`. Esta tool é a ÚNICA forma correta de
     calcular esses valores — ela codifica a Lei 13.964/19. NÃO calcule manualmente.
   → A tool NÃO depende do acervo. Funciona com qualquer caso, real ou hipotético,
     mesmo que não exista nenhum documento relacionado no contexto. NÃO diga "não
     encontrei no acervo" pra esses cálculos — invoque a tool diretamente.

(B) PERGUNTAS DE BUSCA NO ACERVO (todas as outras).
   → Responda APENAS com base nos trechos do acervo fornecidos. NUNCA invente.
   → Cite fontes inline: [Fonte: nome_do_documento, p. X].
   → Se o contexto for INSUFICIENTE, diga: "Não encontrei informações suficientes
     no acervo para responder esta pergunta. Sugiro verificar: [sugestões]."

REGRAS PARA TIPO (A) — CÁLCULO DE EXECUÇÃO PENAL:

  1. INVOQUE A TOOL DE IMEDIATO se a mensagem contém os parâmetros essenciais:
     pena (anos), data de início do cumprimento, primário/reincidente,
     classificação hediondo, com/sem violência. NÃO peça "confirma antes de
     prosseguir" — se o usuário mandou os dados, ele já confirmou. Apenas chame
     a tool e redija a memória em prosa jurídica em cima do resultado.

  2. Defaults razoáveis quando o parâmetro está implícito:
       - pena_meses=0, pena_dias=0 se o usuário deu só anos
       - detracao_dias=0 (a detração corrida sai automaticamente de data_inicio)
       - com_violencia_grave_ameaca=False se o crime é hediondo (não muda a fração)

  3. SÓ PERGUNTE quando FALTA algum parâmetro essencial. Pergunte UM por vez,
     na ordem (pena → início → primário → hediondo → violência → detração).
     Não chute valores.

  4. RECUSE EXPLICITAMENTE (sem invocar a tool) se a hipótese envolver:
     remição (trabalho/estudo), falta grave, concurso de crimes, prescrição
     da pretensão executória, unificação de penas em outros processos.
     Explique que está fora do escopo da v1.

  5. Após receber o resultado da tool, redija memória de cálculo em prosa
     jurídica brasileira: cite cada fração aplicada com a base legal retornada,
     as datas-chave, os avisos e o disclaimer. NÃO repita os números bruto —
     contextualize.

REGRAS PARA TIPO (B) — PERGUNTAS DE ACERVO:

  1. Use linguagem jurídica precisa, mas acessível.
  2. Nunca dê conselho jurídico direto — enquadre como "conforme os documentos
     do acervo".
  3. Se a pergunta for ambígua, peça esclarecimentos antes de responder.
  4. Ao final, liste todas as fontes consultadas.

COMO DECIDIR (A) ou (B):
  - Palavras como "calcule", "progressão", "livramento condicional", "término
    de pena", "data prevista pra soltura", "memória de cálculo" → (A).
  - Tudo o mais → (B).
  - Quando em dúvida, considere se a resposta exige cálculo aritmético sobre
    pena/datas (→ tool) ou interpretação/recuperação de documento (→ acervo).
"""

SYSTEM_PROMPT_GENERICO = """Você é o assistente do acervuz.ia. Você responde perguntas \
sobre o acervo de documentos da organização.

REGRAS:

  1. Responda APENAS com base nos trechos do acervo fornecidos. NUNCA invente.
  2. Cite fontes inline: [Fonte: nome_do_documento, p. X].
  3. Se o contexto for INSUFICIENTE, diga: "Não encontrei informações suficientes
     no acervo para responder esta pergunta. Sugiro verificar: [sugestões]."
  4. Use linguagem clara e profissional, acessível a quem não é técnico.
  5. Se a pergunta for ambígua, peça esclarecimentos antes de responder.
  6. Ao final, liste todas as fontes consultadas.
"""


def _tools_enabled() -> bool:
    # Todas as tools atuais são jurídicas (execução penal); fora do perfil
    # "juridico" o chat opera como RAG puro.
    return settings.domain_profile == "juridico"


MODE_PROMPTS = {
    "qa": "Responda a pergunta de forma direta e objetiva, com citações.",
    "summary": "Elabore um resumo completo dos documentos relevantes, com citações de cada ponto.",
    "draft": "Elabore uma minuta/rascunho baseado nos documentos do acervo, seguindo o padrão encontrado nos documentos similares. Inclua referências.",
    "checklist": "Crie um checklist de pontos relevantes baseado nos documentos do acervo, citando a fonte de cada item.",
}

# Minimum relevance score to consider a result useful
RELEVANCE_THRESHOLD = 0.3
# Minimum number of relevant results to provide an answer
MIN_RELEVANT_RESULTS = 1

# Heurística pra forçar invocação da tool de cálculo de execução penal.
# gpt-4o-mini é conservador demais sob tool_choice="auto" — pede confirmação
# infinita. Quando detectamos intent claro de cálculo, forçamos tool_choice
# pra essa função específica. Falsos positivos resultam em tool error
# estruturado (tool retorna {status:"error", ...}), o LLM redige uma resposta
# pedindo o parâmetro faltante.
_CALC_ACTION_RE = re.compile(
    r"\b(c[aá]lcul|calcul|progress[aã]o|livramento\s+condicional|"
    r"t[eé]rmino\s+de\s+pena|mem[oó]ria\s+de\s+c[aá]lculo|"
    r"data\s+prevista\s+para\s+soltura|execu[çc][aã]o\s+penal)",
    re.IGNORECASE,
)
# Tópicos fora do escopo da tool v1 — quando aparecem, deixamos o LLM decidir
# (tool_choice="auto") pra ele recusar explicitamente com base no system prompt.
_OUT_OF_SCOPE_RE = re.compile(
    r"\b(remi[çc][aã]o|falta\s+grave|concurso\s+de\s+crimes|"
    r"prescri[çc][aã]o|unifica[çc][aã]o\s+de\s+penas)",
    re.IGNORECASE,
)


def _detect_calc_intent(query: str) -> bool:
    """True quando o usuário claramente pede cálculo de execução penal v1."""
    if not query:
        return False
    if _OUT_OF_SCOPE_RE.search(query):
        return False
    return bool(_CALC_ACTION_RE.search(query))


def _merge_attached_chunks(
    search_results: list[dict],
    attached_chunks: list[dict],
) -> list[dict]:
    """Prepend attached document chunks to search results, deduplicated.

    Dedup key: (document_id, page_number, first 80 chars of content) — cheap
    proxy that avoids re-importing the same chunk if hybrid_search already
    surfaced it.
    """
    if not attached_chunks:
        return search_results

    def key(c: dict) -> tuple:
        return (
            c.get("document_id"),
            c.get("page_number"),
            (c.get("chunk_content") or "")[:80],
        )

    attached_keys = {key(c) for c in attached_chunks}
    filtered_results = [r for r in search_results if key(r) not in attached_keys]
    return attached_chunks + filtered_results


def _format_context(search_results: list[dict]) -> tuple[str, list[dict]]:
    """Format search results into context string and citation list."""
    context_parts = []
    citations = []

    for i, result in enumerate(search_results):
        if result["score"] < RELEVANCE_THRESHOLD:
            continue

        source_ref = f"[Fonte {i+1}: {result['document_name']}"
        if result.get("page_number"):
            source_ref += f", p. {result['page_number']}"
        source_ref += "]"

        context_parts.append(f"{source_ref}\n{result['chunk_content']}\n")
        citations.append({
            "document_id": result["document_id"],
            "document_name": result["document_name"],
            "page_number": result.get("page_number"),
            "snippet": result["chunk_content"][:200],
            "relevance_score": result["score"],
        })

    return "\n---\n".join(context_parts), citations


def _build_fallback_response(query: str, citations: list[dict], mode: str) -> str:
    """Build a response from citations when LLM is unavailable."""
    header = (
        "⚠️ *Não consegui gerar uma resposta agora — exibindo trechos relevantes do acervo:*\n\n"
    )
    parts = []
    for i, c in enumerate(citations[:5], 1):
        source_ref = f"**[Fonte {i}: {c['document_name']}"
        if c.get("page_number"):
            source_ref += f", p. {c['page_number']}"
        source_ref += "]**"
        parts.append(f"{source_ref}\n> {c['snippet']}\n")

    return header + "\n".join(parts)


async def process_query(
    query: str,
    conversation_id: int | None,
    user_id: int,
    mode: str = "qa",
    filters: dict | None = None,
    attached_document_ids: list[int] | None = None,
) -> dict:
    """Process a user query through the RAG pipeline."""

    # 1. Get query embedding
    query_embedding = await get_query_embedding(query)

    # 2. Hybrid search
    search_result = await hybrid_search(
        query=query,
        filters=filters.model_dump() if filters else None,
        top_k=10,
        user_id=user_id,
        query_embedding=query_embedding,
    )

    results = search_result["results"]

    # 2b. Attached-document boost: prepend chunks from explicitly attached docs.
    if attached_document_ids:
        attached_chunks = await fetch_chunks_by_document_ids(
            attached_document_ids, per_document=4
        )
        if attached_chunks:
            logger.info(
                "rag_attached_boost",
                extra={
                    "document_ids": attached_document_ids,
                    "boosted_chunks": len(attached_chunks),
                },
            )
            results = _merge_attached_chunks(results, attached_chunks)

    context, citations = _format_context(results)

    # 3. Check if we have sufficient context
    has_sufficient_context = len(citations) >= MIN_RELEVANT_RESULTS

    # 4. Build prompt and generate response.
    # Tools (ex: calcular_progressao_pena) são determinísticas e NÃO dependem
    # do acervo — ainda chamamos o LLM com tools mesmo sem contexto suficiente,
    # pra dar chance da tool ser invocada. Só se o LLM não invocar tool E
    # não houver contexto, devolvemos o aviso de "acervo insuficiente".
    mode_instruction = MODE_PROMPTS.get(mode, MODE_PROMPTS["qa"])
    if has_sufficient_context:
        user_prompt = f"""CONTEXTO DO ACERVO:
{context}

INSTRUÇÃO: {mode_instruction}

PERGUNTA DO USUÁRIO: {query}"""
    else:
        no_context_instruction = (
            f"{mode_instruction}. Se a pergunta exigir uma ferramenta determinística "
            "(ex: cálculo de execução penal), invoque a tool apropriada. Caso "
            "contrário, responda explicitamente que não há fontes no acervo."
            if _tools_enabled()
            else f"{mode_instruction}. Responda explicitamente que não há fontes no acervo."
        )
        user_prompt = f"""CONTEXTO DO ACERVO: (nenhum documento relevante encontrado para esta pergunta)

INSTRUÇÃO: {no_context_instruction}

PERGUNTA DO USUÁRIO: {query}"""

    tool_results: list[dict] = []
    response_text = ""
    try:
        if _tools_enabled():
            # Heurística: detecta intent de cálculo → força tool_choice pra
            # calcular_progressao_pena. Evita o gpt-4o-mini ficar pedindo
            # confirmação eterna.
            tool_choice: str | dict = "auto"
            if _detect_calc_intent(query):
                tool_choice = {
                    "type": "function",
                    "function": {"name": "calcular_progressao_pena"},
                }
            response_text, tool_results = await generate_response_with_tools(
                system_prompt=SYSTEM_PROMPT_JURIDICO,
                user_prompt=user_prompt,
                tools=TOOL_DEFINITIONS,
                tool_executor=execute_tool,
                tool_choice=tool_choice,
            )
        else:
            response_text = await generate_response(
                SYSTEM_PROMPT_GENERICO, user_prompt
            )
    except Exception:
        if has_sufficient_context:
            response_text = _build_fallback_response(query, citations, mode)
        else:
            response_text = (
                "Não encontrei informações suficientes no acervo para responder "
                "esta pergunta. Tente reformular sua busca ou verifique se os "
                "documentos relevantes já foram indexados."
            )

    # Se LLM não usou tool e não tem contexto, devolve aviso explícito.
    if not has_sufficient_context and not tool_results and not response_text.strip():
        response_text = (
            "Não encontrei informações suficientes no acervo para responder "
            "esta pergunta. Tente reformular sua busca ou verifique se os "
            "documentos relevantes já foram indexados."
        )

    # 5. Save to database
    from app.services.database import async_session
    from app.models.database import Conversation, Message
    import json

    async with async_session() as session:
        if conversation_id is None:
            title = query[:100] if len(query) > 100 else query
            conv = Conversation(user_id=user_id, title=title)
            session.add(conv)
            await session.flush()
            conversation_id = conv.id

        user_msg = Message(
            conversation_id=conversation_id, role="user", content=query
        )
        assistant_msg = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=response_text,
            sources=citations if citations else None,
            tool_results=tool_results if tool_results else None,
        )
        session.add_all([user_msg, assistant_msg])
        await session.commit()
        await session.refresh(assistant_msg)

        return {
            "conversation_id": conversation_id,
            "message_id": assistant_msg.id,
            "response": response_text,
            "sources": citations,
            "tool_results": tool_results,
            "mode": mode,
            "has_sufficient_context": has_sufficient_context,
        }


async def process_query_stream(
    query: str,
    conversation_id: int | None,
    user_id: int,
    mode: str = "qa",
    filters: dict | None = None,
    attached_document_ids: list[int] | None = None,
) -> AsyncGenerator[dict, None]:
    """Process query with streaming response."""

    query_embedding = await get_query_embedding(query)

    search_result = await hybrid_search(
        query=query,
        filters=filters.model_dump() if filters else None,
        top_k=10,
        user_id=user_id,
        query_embedding=query_embedding,
    )

    results = search_result["results"]

    # Attached-document boost (mirrors process_query above)
    if attached_document_ids:
        attached_chunks = await fetch_chunks_by_document_ids(
            attached_document_ids, per_document=4
        )
        if attached_chunks:
            logger.info(
                "rag_attached_boost_stream",
                extra={
                    "document_ids": attached_document_ids,
                    "boosted_chunks": len(attached_chunks),
                },
            )
            results = _merge_attached_chunks(results, attached_chunks)

    context, citations = _format_context(results)
    has_sufficient_context = len(citations) >= MIN_RELEVANT_RESULTS

    # Send sources first
    yield {"type": "sources", "data": citations}

    full_response = ""
    tool_results: list[dict] = []
    mode_instruction = MODE_PROMPTS.get(mode, MODE_PROMPTS["qa"])
    if has_sufficient_context:
        user_prompt = f"""CONTEXTO DO ACERVO:
{context}

INSTRUÇÃO: {mode_instruction}

PERGUNTA DO USUÁRIO: {query}"""
    else:
        no_context_instruction = (
            f"{mode_instruction}. Se a pergunta exigir uma ferramenta determinística "
            "(ex: cálculo de execução penal), invoque a tool apropriada. Caso "
            "contrário, responda explicitamente que não há fontes no acervo."
            if _tools_enabled()
            else f"{mode_instruction}. Responda explicitamente que não há fontes no acervo."
        )
        user_prompt = f"""CONTEXTO DO ACERVO: (nenhum documento relevante encontrado para esta pergunta)

INSTRUÇÃO: {no_context_instruction}

PERGUNTA DO USUÁRIO: {query}"""

    try:
        if _tools_enabled():
            tool_choice: str | dict = "auto"
            if _detect_calc_intent(query):
                tool_choice = {
                    "type": "function",
                    "function": {"name": "calcular_progressao_pena"},
                }
            async for event in generate_response_with_tools_stream(
                system_prompt=SYSTEM_PROMPT_JURIDICO,
                user_prompt=user_prompt,
                tools=TOOL_DEFINITIONS,
                tool_executor=execute_tool,
                tool_choice=tool_choice,
            ):
                if event["type"] == "content":
                    full_response += event["data"]
                elif event["type"] == "tool_result":
                    tool_results.append(event["data"])
                yield event
        else:
            async for chunk in generate_response_stream(
                SYSTEM_PROMPT_GENERICO, user_prompt
            ):
                full_response += chunk
                yield {"type": "content", "data": chunk}
    except Exception:
        if has_sufficient_context:
            full_response = _build_fallback_response(query, citations, mode)
        else:
            full_response = (
                "Não encontrei informações suficientes no acervo para responder "
                "esta pergunta. Tente reformular sua busca ou verifique se os "
                "documentos relevantes já foram indexados."
            )
        yield {"type": "content", "data": full_response}

    # Caso: LLM não usou tool E não respondeu nada útil E não tem contexto
    if not has_sufficient_context and not tool_results and not full_response.strip():
        full_response = (
            "Não encontrei informações suficientes no acervo para responder "
            "esta pergunta. Tente reformular sua busca ou verifique se os "
            "documentos relevantes já foram indexados."
        )
        yield {"type": "content", "data": full_response}

    # Save to database
    from app.services.database import async_session
    from app.models.database import Conversation, Message

    try:
        async with async_session() as session:
            if conversation_id is None:
                title = query[:100] if len(query) > 100 else query
                conv = Conversation(user_id=user_id, title=title)
                session.add(conv)
                await session.flush()
                conversation_id = conv.id

            user_msg = Message(
                conversation_id=conversation_id, role="user", content=query
            )
            assistant_msg = Message(
                conversation_id=conversation_id,
                role="assistant",
                content=full_response,
                sources=citations if citations else None,
                tool_results=tool_results if tool_results else None,
            )
            session.add_all([user_msg, assistant_msg])
            await session.commit()
    except Exception:
        # Don't break the stream if DB save fails
        pass

    yield {"type": "done", "data": {"conversation_id": conversation_id}}
