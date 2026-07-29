"""acervuz.ia Telegram Bot - Quick legal research via chat."""

import html
import os

import httpx
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

API_URL = os.getenv("APP_URL", "http://localhost:8000")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
ALLOWED_USERS = os.getenv("TELEGRAM_ALLOWED_USERS", "").split(",")

# Store user sessions (telegram_id -> api_token)
# NOTE (MVP): Tokens are stored in plain memory. Acceptable for MVP since the bot
# runs in a private container, but for production consider encrypted storage or
# a proper session backend. Tokens are checked for expiry before each use.
_sessions: dict[str, str] = {}


def _is_token_expired(token: str) -> bool:
    """Check if a JWT token has expired by decoding the payload."""
    import base64
    import json
    import time

    try:
        # JWT is header.payload.signature — decode payload (no verification needed
        # here since the API will reject invalid tokens anyway)
        payload_b64 = token.split(".")[1]
        # Add padding if needed
        padding = 4 - len(payload_b64) % 4
        if padding != 4:
            payload_b64 += "=" * padding
        payload = json.loads(base64.urlsafe_b64decode(payload_b64))
        exp = payload.get("exp", 0)
        return time.time() >= exp
    except Exception:
        return True  # treat decode failures as expired


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 <b>Bem-vindo ao acervuz.ia</b>\n\n"
        "Pesquisa jurídica no acervo do escritório, com respostas "
        "fundamentadas em citações das peças e da jurisprudência.\n\n"
        "<b>Como começar:</b>\n"
        "1. <code>/login &lt;e-mail&gt; &lt;senha&gt;</code>\n"
        "2. Envie sua pergunta\n\n"
        "Use /help pra ver todos os comandos.",
        parse_mode=ParseMode.HTML,
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "<b>Como usar</b>\n\n"
        "1. <code>/login seu@email.com suasenha</code>\n"
        "2. Envie sua pergunta livremente\n"
        "3. Receba a resposta com as fontes\n\n"
        "<b>Comandos</b>\n"
        "• /resumo &lt;id&gt; — resumo de um documento específico\n"
        "• /status — status do sistema\n"
        "• /help — esta mensagem",
        parse_mode=ParseMode.HTML,
    )


async def login(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /login <e-mail> <senha>")
        return

    email, password = context.args[0], context.args[1]
    user_id = str(update.effective_user.id)

    # Check allowed users
    if ALLOWED_USERS[0] and user_id not in ALLOWED_USERS:
        await update.message.reply_text("Acesso não autorizado.")
        return

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{API_URL}/api/auth/login",
                data={"username": email, "password": password},
            )
            if response.status_code == 200:
                token = response.json()["access_token"]
                _sessions[user_id] = token
                await update.message.reply_text("Login realizado com sucesso!")
                # Delete the message with credentials for security
                await update.message.delete()
            else:
                await update.message.reply_text("E-mail ou senha incorretos.")
        except Exception:
            await update.message.reply_text("Erro ao conectar ao servidor.")


async def handle_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    token = _sessions.get(user_id)

    if not token:
        await update.message.reply_text(
            "Faça login primeiro: /login <e-mail> <senha>"
        )
        return

    if _is_token_expired(token):
        del _sessions[user_id]
        await update.message.reply_text("Sessão expirada. Faça /login novamente.")
        return

    question = update.message.text
    thinking = await update.message.reply_text("🔎 Buscando no acervo...")

    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(
                f"{API_URL}/api/chat/message",
                json={"message": question, "mode": "qa"},
                headers={"Authorization": f"Bearer {token}"},
            )

            if response.status_code == 401:
                del _sessions[user_id]
                await thinking.edit_text("Sessão expirada. Faça /login novamente.")
                return

            data = response.json()
            answer = html.escape(data["response"])

            sources = data.get("sources", [])
            if sources:
                answer += "\n\n📚 <b>Fontes</b>"
                for s in sources[:5]:
                    page = f", p. {s['page_number']}" if s.get("page_number") else ""
                    doc = html.escape(s["document_name"])
                    answer += f"\n• <i>{doc}</i>{page}"

            if len(answer) > 4000:
                answer = answer[:3997] + "..."

            await thinking.edit_text(answer, parse_mode=ParseMode.HTML)

        except Exception:
            await thinking.edit_text(
                "Erro ao processar sua pergunta. Tente novamente."
            )


async def resumo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    token = _sessions.get(user_id)

    if not token:
        await update.message.reply_text("Faça login primeiro: /login <e-mail> <senha>")
        return

    if _is_token_expired(token):
        del _sessions[user_id]
        await update.message.reply_text("Sessão expirada. Faça /login novamente.")
        return

    if not context.args:
        await update.message.reply_text("Uso: /resumo <id_do_documento>")
        return

    doc_id = context.args[0]
    thinking = await update.message.reply_text(
        f"📄 Resumindo documento <code>{html.escape(doc_id)}</code>...",
        parse_mode=ParseMode.HTML,
    )

    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(
                f"{API_URL}/api/chat/message",
                json={
                    "message": f"Faça um resumo completo do documento ID {doc_id}",
                    "mode": "summary",
                },
                headers={"Authorization": f"Bearer {token}"},
            )
            data = response.json()
            answer = html.escape(data["response"])
            if len(answer) > 4000:
                answer = answer[:3997] + "..."
            await thinking.edit_text(answer, parse_mode=ParseMode.HTML)
        except Exception:
            await thinking.edit_text("Erro ao gerar resumo.")


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{API_URL}/api/health")
            data = response.json()
            await update.message.reply_text(
                f"Status: {data['status']}\n"
                f"Versão: {data.get('version', 'N/A')}"
            )
        except Exception:
            await update.message.reply_text("Servidor indisponível.")


def main():
    if not BOT_TOKEN:
        print("TELEGRAM_BOT_TOKEN not set. Bot disabled.")
        return

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("login", login))
    app.add_handler(CommandHandler("resumo", resumo))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_question))

    print("acervuz.ia Telegram Bot started.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
