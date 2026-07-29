"""LLM service - supports local (Ollama) and cloud (OpenAI) modes.

Cloud mode (OpenAI) suporta tool use (function calling) via
`generate_response_with_tools` e `generate_response_with_tools_stream`.
Ollama NÃO suporta tool use nesta versão — chamadas com tools=[...]
caem no fluxo simples sem invocação de função.
"""

from typing import Any, AsyncGenerator

from app.config import settings


# ── API pública pra resposta sem tools ──────────────────────────────────────


async def generate_response(system_prompt: str, user_prompt: str) -> str:
    """Generate a complete response from the LLM."""
    if settings.llm_mode == "local":
        return await _ollama_generate(system_prompt, user_prompt)
    else:
        return await _openai_generate(system_prompt, user_prompt)


async def generate_response_stream(
    system_prompt: str, user_prompt: str
) -> AsyncGenerator[str, None]:
    """Stream response chunks from the LLM."""
    if settings.llm_mode == "local":
        async for chunk in _ollama_stream(system_prompt, user_prompt):
            yield chunk
    else:
        async for chunk in _openai_stream(system_prompt, user_prompt):
            yield chunk


# ── API pública pra resposta com tools (function calling) ──────────────────


async def generate_response_with_tools(
    system_prompt: str,
    user_prompt: str,
    tools: list[dict[str, Any]],
    tool_executor,
    tool_choice: str | dict[str, Any] = "auto",
) -> tuple[str, list[dict[str, Any]]]:
    """Gera resposta com possibilidade de invocação de tools.

    Args:
        system_prompt: prompt do sistema.
        user_prompt: prompt do usuário (já com contexto RAG).
        tools: lista de definições de tools (formato OpenAI function calling).
        tool_executor: callable `(name, args) -> dict` que executa a tool.

    Returns:
        Tupla `(final_text, tool_results)`. `tool_results` é lista vazia se o
        LLM não invocou nenhuma tool. Cada item é o dict retornado pelo
        executor da tool, anotado com `tool_call_id` e `arguments`.

    Notas:
        - Ollama (local): fallback pra `_ollama_generate` sem tool use.
        - OpenAI (cloud): loop de até 3 rounds de tool calls.
    """
    if settings.llm_mode == "local":
        text = await _ollama_generate(system_prompt, user_prompt)
        return text, []
    return await _openai_with_tools(
        system_prompt, user_prompt, tools, tool_executor, tool_choice
    )


async def generate_response_with_tools_stream(
    system_prompt: str,
    user_prompt: str,
    tools: list[dict[str, Any]],
    tool_executor,
    tool_choice: str | dict[str, Any] = "auto",
) -> AsyncGenerator[dict[str, Any], None]:
    """Versão streaming. Yields eventos:

      {"type": "tool_call_started", "data": {"name": ..., "arguments": ...}}
      {"type": "tool_result", "data": <dict retornado pelo executor>}
      {"type": "content", "data": "<chunk de texto>"}

    Ollama: cai no fluxo simples (só `content`).
    """
    if settings.llm_mode == "local":
        async for chunk in _ollama_stream(system_prompt, user_prompt):
            yield {"type": "content", "data": chunk}
        return
    async for event in _openai_with_tools_stream(
        system_prompt, user_prompt, tools, tool_executor, tool_choice
    ):
        yield event


# ── Ollama (Local) ───────────────────────────────────────────────────────────

async def _ollama_generate(system_prompt: str, user_prompt: str) -> str:
    import httpx

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{settings.ollama_host}/api/chat",
            json={
                "model": settings.ollama_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "stream": False,
            },
        )
        response.raise_for_status()
        return response.json()["message"]["content"]


async def _ollama_stream(
    system_prompt: str, user_prompt: str
) -> AsyncGenerator[str, None]:
    import httpx

    async with httpx.AsyncClient(timeout=120.0) as client:
        async with client.stream(
            "POST",
            f"{settings.ollama_host}/api/chat",
            json={
                "model": settings.ollama_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "stream": True,
            },
        ) as response:
            import json

            async for line in response.aiter_lines():
                if line:
                    data = json.loads(line)
                    if content := data.get("message", {}).get("content"):
                        yield content


# ── OpenAI (Cloud) ───────────────────────────────────────────────────────────

async def _openai_generate(system_prompt: str, user_prompt: str) -> str:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    response = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.1,
        max_tokens=2000,
    )
    return response.choices[0].message.content


async def _openai_stream(
    system_prompt: str, user_prompt: str
) -> AsyncGenerator[str, None]:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    stream = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.1,
        max_tokens=2000,
        stream=True,
    )
    async for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


# ── OpenAI tool use ──────────────────────────────────────────────────────────

MAX_TOOL_ROUNDS = 3  # proteção contra loops infinitos de tool calls


async def _openai_with_tools(
    system_prompt: str,
    user_prompt: str,
    tools: list[dict[str, Any]],
    tool_executor,
    tool_choice: str | dict[str, Any] = "auto",
) -> tuple[str, list[dict[str, Any]]]:
    from openai import AsyncOpenAI
    import json

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    tool_results: list[dict[str, Any]] = []
    # tool_choice forçado vale só pra 1ª rodada; depois volta pra "auto" pro LLM
    # poder responder em texto (não forçar novo tool call em loop).
    current_tool_choice = tool_choice

    for _round in range(MAX_TOOL_ROUNDS):
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            tools=tools,
            tool_choice=current_tool_choice,
            temperature=0.1,
            max_tokens=2000,
        )
        current_tool_choice = "auto"
        msg = response.choices[0].message
        if not msg.tool_calls:
            return msg.content or "", tool_results

        # Append assistant message com tool_calls
        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in msg.tool_calls
            ],
        })

        # Executa cada tool call
        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            result = tool_executor(tc.function.name, args)
            annotated = {
                **result,
                "tool_call_id": tc.id,
                "tool_name": tc.function.name,
                "arguments": args,
            }
            tool_results.append(annotated)
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result, ensure_ascii=False, default=str),
            })

    # Atingiu MAX_TOOL_ROUNDS — força resposta final sem tools
    final = await client.chat.completions.create(
        model=settings.openai_model,
        messages=messages,
        temperature=0.1,
        max_tokens=2000,
    )
    return final.choices[0].message.content or "", tool_results


async def _openai_with_tools_stream(
    system_prompt: str,
    user_prompt: str,
    tools: list[dict[str, Any]],
    tool_executor,
    tool_choice: str | dict[str, Any] = "auto",
) -> AsyncGenerator[dict[str, Any], None]:
    """Stream com tool use.

    Estratégia: faz a 1ª chamada NÃO-streaming pra resolver tool_calls (precisa
    do JSON inteiro pra executar). Depois faz a chamada final em streaming
    com o resultado da tool no histórico, emitindo tokens.
    """
    from openai import AsyncOpenAI
    import json

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    current_tool_choice = tool_choice

    rounds = 0
    while rounds < MAX_TOOL_ROUNDS:
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            tools=tools,
            tool_choice=current_tool_choice,
            temperature=0.1,
            max_tokens=2000,
        )
        current_tool_choice = "auto"
        msg = response.choices[0].message
        if not msg.tool_calls:
            # Sem tool calls — stream do conteúdo direto
            if msg.content:
                yield {"type": "content", "data": msg.content}
            return

        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in msg.tool_calls
            ],
        })

        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            yield {
                "type": "tool_call_started",
                "data": {"name": tc.function.name, "arguments": args},
            }
            result = tool_executor(tc.function.name, args)
            annotated = {
                **result,
                "tool_call_id": tc.id,
                "tool_name": tc.function.name,
                "arguments": args,
            }
            yield {"type": "tool_result", "data": annotated}
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result, ensure_ascii=False, default=str),
            })

        rounds += 1

        # Após tools executadas, tenta resposta final em streaming
        stream = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0.1,
            max_tokens=2000,
            stream=True,
        )
        any_tool_call_in_stream = False
        async for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.tool_calls:
                any_tool_call_in_stream = True
                # LLM quer chamar mais uma tool — sai do stream e volta pro loop
                break
            if delta.content:
                yield {"type": "content", "data": delta.content}
        if not any_tool_call_in_stream:
            return
        # se chegou aqui, há nova rodada de tool calls — refaz não-streaming
