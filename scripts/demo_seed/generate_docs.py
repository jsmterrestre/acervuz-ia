"""
Gerador de PDFs jurídicos fictícios para demo do acervuz.ia.

Lê o blueprint (blueprint.py) e, para cada Doc de cada Process:
 1. Constrói um prompt detalhado para OpenAI.
 2. Chama gpt-4o-mini (async, com semáforo de 5 e backoff em 429).
 3. Renderiza o retorno em PDF A4 via reportlab com:
    - cabeçalho do escritório, watermark diagonal, paginação.
 4. Salva em data/demo/pdfs/{slug}_{seq:02d}_{tipo}.pdf.
 5. Suporta retomada: pula arquivo já existente.

Execução:
    source .venv/bin/activate
    python scripts/demo_seed/generate_docs.py
"""
from __future__ import annotations

import asyncio
import os
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from dotenv import load_dotenv

# ─── Import local do blueprint ──────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from blueprint import (  # noqa: E402
    PROCESSES,
    CLIENTS,
    FIRM,
    get_client,
    Doc,
    Process,
)

# ─── Config ─────────────────────────────────────────────────────────────────
PROJECT_ROOT = SCRIPT_DIR.parent.parent
ENV_PATH = PROJECT_ROOT / ".env"
load_dotenv(ENV_PATH)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if not OPENAI_API_KEY:
    print("[ERR] OPENAI_API_KEY ausente no .env", file=sys.stderr)
    sys.exit(1)

OUTPUT_DIR = PROJECT_ROOT / "data" / "demo" / "pdfs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MAX_CONCURRENCY = 5
MAX_RETRIES = 5

# Estimativa de tokens: ~500 palavras por página, ~1.3 token/palavra => 650/pg.
# Damos folga para o modelo respirar (max_tokens ~ 1000 por página pedida).
TOKENS_PER_PAGE = 1000

# Words per page target for prompt instruction
WORDS_PER_PAGE = 500

# OpenAI pricing (gpt-4o-mini, Apr 2026 reference)
PRICE_IN_PER_MTOK = 0.15   # USD por 1M tokens input
PRICE_OUT_PER_MTOK = 0.60  # USD por 1M tokens output

# ─── Reportlab imports ──────────────────────────────────────────────────────
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Spacer,
)

# Fontes com suporte pleno a PT-BR
FONTS_BASE = Path("/usr/share/fonts/truetype/noto")
pdfmetrics.registerFont(TTFont("Serif", str(FONTS_BASE / "NotoSerif-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Serif-Bold", str(FONTS_BASE / "NotoSerif-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Serif-Italic", str(FONTS_BASE / "NotoSerif-Italic.ttf")))
pdfmetrics.registerFont(TTFont("Serif-BoldItalic", str(FONTS_BASE / "NotoSerif-BoldItalic.ttf")))
from reportlab.pdfbase.pdfmetrics import registerFontFamily  # noqa: E402
registerFontFamily(
    "Serif",
    normal="Serif",
    bold="Serif-Bold",
    italic="Serif-Italic",
    boldItalic="Serif-BoldItalic",
)

# ─── OpenAI client ──────────────────────────────────────────────────────────
from openai import AsyncOpenAI, APIStatusError, APIConnectionError, RateLimitError  # noqa: E402

openai_client = AsyncOpenAI(api_key=OPENAI_API_KEY)


# ─── Prompt building ────────────────────────────────────────────────────────
def build_messages(process: Process, doc: Doc) -> list[dict]:
    client = get_client(process.cliente_slug)
    firm_block = (
        f"Nome: {FIRM['nome']}\n"
        f"{FIRM['oab_sp']}\n"
        f"Endereço: {FIRM['endereco']}\n"
        f"Telefone: {FIRM['telefone']} — E-mail: {FIRM['email']}\n"
        f"Sócios principais:\n - " + "\n - ".join(FIRM["socios_principais"])
    )

    client_block = (
        f"{client.nome_legal} ({'PJ' if client.tipo == 'PJ' else 'PF'})\n"
        f"{'CNPJ' if client.tipo == 'PJ' else 'CPF'}: {client.cnpj_cpf}\n"
        f"Endereço: {client.endereco}\n"
        f"Contexto: {client.resumo}"
    )

    process_block = (
        f"Nº do processo/caso: {process.case_number}\n"
        f"Tribunal/órgão: {process.tribunal}\n"
        f"Vara/órgão: {process.vara_ou_orgao}\n"
        f"Natureza: {process.natureza}\n"
        f"Polo do escritório: {process.polo_escritorio}\n"
        f"Parte contrária: {process.parte_contraria_nome} "
        f"({process.parte_contraria_cpf_cnpj})\n"
        f"Valor da causa: {process.valor_causa}\n"
        f"Status atual: {process.status_atual}\n"
        f"Resumo do caso:\n{process.resumo_caso}\n"
        f"Matérias: {', '.join(process.materias)}\n"
        f"Pedidos/Objeto:\n - " + "\n - ".join(process.pedidos_ou_objeto)
    )

    # Tese central só faz sentido quando o escritório redige
    tese_block = ""
    if doc.autor == "escritorio" or process.polo_escritorio == "consultivo":
        tese_block = f"\n\nTESE CENTRAL DA DEFESA/ATUAÇÃO:\n{process.tese_central}"

    # Quem assina / de quem é a peça
    autor_mapping = {
        "escritorio": f"Redija do ponto de vista do escritório {FIRM['nome']}, atuando em favor de {client.nome_legal}.",
        "parte_contraria": f"Redija do ponto de vista da parte contrária ({process.parte_contraria_nome}) ou de seu advogado.",
        "juiz": "Redija como ato judicial emanado do juiz da causa, com a formalidade e impessoalidade típicas.",
        "perito": "Redija como perito judicial nomeado, em tom técnico-pericial imparcial.",
        "mpt": "Redija como Procurador(a) do Ministério Público do Trabalho, usando a formalidade típica do MPT.",
        "sindicato": "Redija como advogado do sindicato autor, em tom combativo mas formal.",
        "consultivo": f"Redija como minuta elaborada pelo escritório {FIRM['nome']} no âmbito consultivo.",
    }
    autor_instr = autor_mapping.get(doc.autor, "Redija em tom forense adequado.")

    natureza_especialidade = {
        "trabalhista_individual": "direito do trabalho",
        "trabalhista_coletiva": "direito coletivo do trabalho",
        "acao_civil_publica": "direito do trabalho e tutela coletiva (MPT)",
        "civel": "direito civil",
        "civel_desapropriacao": "direito administrativo e desapropriações",
        "civel_cobranca": "direito civil contratual",
        "consultivo": "direito empresarial e consultivo",
    }.get(process.natureza, "direito forense brasileiro")

    system_prompt = (
        f"Você é advogado sênior do escritório {FIRM['nome']}, em Ribeirão Preto/SP, "
        f"especialista em {natureza_especialidade}. Redija peças jurídicas fictícias "
        "em português brasileiro formal, estilo forense autêntico. Use artigos de lei, "
        "súmulas e jurisprudência brasileira reais e pertinentes ao caso (CLT, CPC, CC, "
        "CF, Súmulas TST/STJ/STF, OJs da SDI, Leis específicas citadas no contexto). "
        "NÃO inclua disclaimers de fictício no corpo do texto (o watermark cuida disso). "
        "NÃO use markdown (nada de #, **, listas com -). Use APENAS texto corrido. "
        "Use seções numeradas em caixa alta quando fizer sentido (ex: "
        "'I — DOS FATOS', 'II — DO DIREITO', 'III — DOS PEDIDOS'). "
        "Separe parágrafos com uma linha em branco. "
        "Use linguagem forense brasileira genuína, evitando anglicismos e "
        "expressões artificiais."
    )

    user_prompt = (
        "═══ DADOS DO ESCRITÓRIO ═══\n"
        f"{firm_block}\n\n"
        "═══ CLIENTE ═══\n"
        f"{client_block}\n\n"
        "═══ PROCESSO / CASO ═══\n"
        f"{process_block}"
        f"{tese_block}\n\n"
        "═══ DOCUMENTO A REDIGIR ═══\n"
        f"Tipo: {doc.tipo}\n"
        f"Título: {doc.titulo}\n"
        f"Data: {doc.data}\n"
        f"Autor/origem: {doc.autor}\n"
        f"Tamanho aproximado: {doc.paginas_hint} página(s) A4 "
        f"(~{doc.paginas_hint * WORDS_PER_PAGE} palavras).\n\n"
        f"{autor_instr}\n\n"
        "INSTRUÇÕES ESPECÍFICAS DESTE DOCUMENTO:\n"
        f"{doc.instrucoes_llm or '(sem instruções adicionais — siga o padrão forense clássico do tipo)'}\n\n"
        f"Gere agora o {doc.titulo} completo, em aproximadamente "
        f"{doc.paginas_hint} página(s) A4 de texto corrido. "
        "NÃO inclua o título novamente no corpo (ele já irá renderizado no cabeçalho). "
        "Comece pelo tratamento formal adequado (ex: 'Excelentíssimo Senhor Doutor Juiz...', "
        "'MM. Juízo', 'Senhores Desembargadores', etc., conforme o tipo). "
        "Ao final, inclua fechamento formal (local, data por extenso, assinatura "
        "com nome do advogado + OAB, quando couber)."
    )

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


# ─── OpenAI call w/ backoff ─────────────────────────────────────────────────
@dataclass
class GenResult:
    text: str
    tokens_in: int
    tokens_out: int


async def call_openai(messages: list[dict], max_tokens: int) -> GenResult:
    delay = 2.0
    last_err: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = await openai_client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=messages,
                temperature=0.6,
                max_tokens=max_tokens,
            )
            text = resp.choices[0].message.content or ""
            usage = resp.usage
            return GenResult(
                text=text.strip(),
                tokens_in=usage.prompt_tokens if usage else 0,
                tokens_out=usage.completion_tokens if usage else 0,
            )
        except (RateLimitError, APIConnectionError) as e:
            last_err = e
            await asyncio.sleep(delay)
            delay = min(delay * 2, 30)
        except APIStatusError as e:
            # 429/5xx transientes
            if e.status_code in (408, 409, 425, 429, 500, 502, 503, 504):
                last_err = e
                await asyncio.sleep(delay)
                delay = min(delay * 2, 30)
            else:
                raise
    raise RuntimeError(
        f"OpenAI falhou após {MAX_RETRIES} tentativas: "
        f"{type(last_err).__name__ if last_err else 'unknown'}"
    )


# ─── PDF rendering ──────────────────────────────────────────────────────────
WATERMARK_TEXT = "DOCUMENTO FICTÍCIO — DEMONSTRAÇÃO ACERVUZ.IA"


def _draw_watermark_and_chrome(canvas, doc_tpl, *, header_lines: list[str]):
    """Callback do PageTemplate: desenha cabeçalho, watermark e rodapé."""
    canvas.saveState()

    # ─── Watermark diagonal ─────────────────────────────────────────
    canvas.setFillAlpha(0.08)
    canvas.setFillColor(colors.grey)
    canvas.setFont("Serif-Bold", 48)
    canvas.translate(A4[0] / 2, A4[1] / 2)
    canvas.rotate(35)
    canvas.drawCentredString(0, 0, WATERMARK_TEXT)
    canvas.rotate(-35)
    canvas.translate(-A4[0] / 2, -A4[1] / 2)
    canvas.setFillAlpha(1.0)

    # ─── Cabeçalho do escritório ────────────────────────────────────
    canvas.setFillColor(colors.black)
    canvas.setFont("Serif-Bold", 10)
    canvas.drawString(2 * cm, A4[1] - 1.3 * cm, header_lines[0])
    canvas.setFont("Serif", 8)
    y = A4[1] - 1.6 * cm
    for line in header_lines[1:]:
        canvas.drawString(2 * cm, y, line)
        y -= 0.35 * cm
    # Linha separadora sutil
    canvas.setStrokeColor(colors.grey)
    canvas.setLineWidth(0.3)
    canvas.line(2 * cm, y + 0.1 * cm, A4[0] - 2 * cm, y + 0.1 * cm)

    # ─── Rodapé com número de página ────────────────────────────────
    canvas.setFont("Serif", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(
        A4[0] - 2 * cm,
        1.2 * cm,
        f"Pág. {canvas.getPageNumber()}",
    )
    canvas.drawString(
        2 * cm,
        1.2 * cm,
        "Documento fictício — uso restrito à demonstração do acervuz.ia",
    )

    canvas.restoreState()


def _clean_llm_text(text: str) -> str:
    """Remove markdown residual e normaliza espaços."""
    # Remove blocos de código markdown acidentais
    text = re.sub(r"```[^\n]*\n", "", text)
    text = text.replace("```", "")
    # Remove bold/italic markdown deixando o conteúdo
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\1", text)
    # Headings markdown -> texto simples em caixa alta
    def _heading(m: re.Match) -> str:
        return m.group(2).upper()
    text = re.sub(r"^(#{1,6})\s+(.+)$", _heading, text, flags=re.MULTILINE)
    # Bullet "- " virando parágrafo normal
    text = re.sub(r"^\s*[-•]\s+", "", text, flags=re.MULTILINE)
    return text.strip()


def _escape_html(text: str) -> str:
    """Escape mínimo para reportlab Paragraph."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def render_pdf(
    *,
    output_path: Path,
    process: Process,
    doc: Doc,
    body_text: str,
) -> None:
    client = get_client(process.cliente_slug)
    body_text = _clean_llm_text(body_text)

    header_lines = [
        FIRM["nome"],
        f"{FIRM['oab_sp']} — {FIRM['endereco']}",
        f"{FIRM['telefone']} — {FIRM['email']}",
    ]

    # Frame ocupando a maior parte da página; cabeçalho no topo
    page_w, page_h = A4
    left_margin = 2.5 * cm
    right_margin = 2.5 * cm
    top_margin = 3.5 * cm  # espaço pro cabeçalho
    bottom_margin = 2.0 * cm

    frame = Frame(
        left_margin,
        bottom_margin,
        page_w - left_margin - right_margin,
        page_h - top_margin - bottom_margin,
        showBoundary=0,
    )

    doc_tpl = BaseDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=left_margin,
        rightMargin=right_margin,
        topMargin=top_margin,
        bottomMargin=bottom_margin,
        title=doc.titulo,
        author=FIRM["nome"],
        subject=f"{process.case_number} — {doc.tipo}",
    )

    def _on_page(canv, d):
        _draw_watermark_and_chrome(canv, d, header_lines=header_lines)

    doc_tpl.addPageTemplates([
        PageTemplate(id="default", frames=[frame], onPage=_on_page)
    ])

    # ─── Styles ─────────────────────────────────────────────────────
    style_title = ParagraphStyle(
        "Title",
        fontName="Serif-Bold",
        fontSize=13,
        leading=16,
        alignment=1,  # centro
        spaceAfter=10,
    )
    style_meta = ParagraphStyle(
        "Meta",
        fontName="Serif",
        fontSize=9,
        leading=11,
        alignment=1,
        textColor=colors.grey,
        spaceAfter=14,
    )
    style_body = ParagraphStyle(
        "Body",
        fontName="Serif",
        fontSize=11,
        leading=15,
        alignment=4,  # justified
        firstLineIndent=1.0 * cm,
        spaceAfter=6,
    )
    style_section = ParagraphStyle(
        "Section",
        fontName="Serif-Bold",
        fontSize=11.5,
        leading=14,
        alignment=1,
        spaceBefore=10,
        spaceAfter=6,
        textTransform="uppercase",
    )

    # ─── Flowables ──────────────────────────────────────────────────
    flowables: list = []

    # Título
    flowables.append(Paragraph(_escape_html(doc.titulo), style_title))

    # Metadata do processo
    parte_label = "Reclamante" if "trabalhista" in process.natureza else "Parte Autora"
    if process.polo_escritorio == "ativo":
        # escritório no polo ativo
        polo_cliente = parte_label
        polo_contrario = "Reclamada" if "trabalhista" in process.natureza else "Parte Ré"
    elif process.polo_escritorio == "passivo":
        polo_cliente = "Reclamada" if "trabalhista" in process.natureza else "Parte Ré"
        polo_contrario = parte_label
    else:
        polo_cliente = "Parte"
        polo_contrario = "Contraparte"

    if process.natureza == "consultivo":
        meta_lines = [
            f"Caso consultivo — {process.case_number}",
            f"Cliente: {client.nome_legal}",
            f"Contraparte: {process.parte_contraria_nome}",
            f"Valor/Objeto: {process.valor_causa}",
            f"Data: {doc.data}",
        ]
    else:
        meta_lines = [
            f"Processo nº {process.case_number}",
            f"{process.tribunal} — {process.vara_ou_orgao}",
            f"{polo_cliente}: {client.nome_legal}",
            f"{polo_contrario}: {process.parte_contraria_nome}",
            f"Valor da causa: {process.valor_causa} — Data: {doc.data}",
        ]
    meta_joined = "<br/>".join(_escape_html(l) for l in meta_lines)
    flowables.append(Paragraph(meta_joined, style_meta))
    flowables.append(Spacer(1, 0.3 * cm))

    # Corpo — parágrafos separados por linha em branco; seções em caixa alta
    # detectadas por regex viram style_section.
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body_text) if p.strip()]
    section_re = re.compile(
        r"^(?:[IVXLCDM]+\s*[—\-]\s*[A-ZÁÀÂÃÉÊÍÓÔÕÚÇ0-9\s,.'/()]+|"
        r"(?:CL[ÁA]USULA|CAP[ÍI]TULO|SE[ÇC][ÃA]O)\s+[A-ZÁ-Ú0-9]+[^a-z]*)$"
    )
    for para in paragraphs:
        # Quebras de linha internas no meio de um parágrafo viram <br/>.
        safe = _escape_html(para).replace("\n", "<br/>")
        # Detecta se a linha toda é um título de seção curto em caixa alta
        if len(para) <= 120 and section_re.match(para.strip()):
            flowables.append(Paragraph(safe, style_section))
        else:
            flowables.append(Paragraph(safe, style_body))

    doc_tpl.build(flowables)


# ─── Worker & orchestration ─────────────────────────────────────────────────
@dataclass
class Job:
    process: Process
    doc: Doc
    output_path: Path


def sanitize_filename(s: str) -> str:
    s = re.sub(r"[^\w\-]+", "_", s, flags=re.UNICODE)
    return s.strip("_").lower()


def build_jobs() -> list[Job]:
    jobs: list[Job] = []
    for process in PROCESSES:
        slug = process.slug
        for doc in process.docs:
            tipo = sanitize_filename(doc.tipo)
            filename = f"{slug}_{doc.sequence:02d}_{tipo}.pdf"
            jobs.append(Job(
                process=process,
                doc=doc,
                output_path=OUTPUT_DIR / filename,
            ))
    return jobs


@dataclass
class JobOutcome:
    job: Job
    status: str  # "OK" | "SKIP" | "ERR"
    message: str = ""
    tokens_in: int = 0
    tokens_out: int = 0
    elapsed: float = 0.0


async def process_job(job: Job, sem: asyncio.Semaphore) -> JobOutcome:
    if job.output_path.exists() and job.output_path.stat().st_size > 1024:
        return JobOutcome(job=job, status="SKIP",
                          message="já existe")

    async with sem:
        t0 = time.time()
        try:
            messages = build_messages(job.process, job.doc)
            max_tokens = min(8000, job.doc.paginas_hint * TOKENS_PER_PAGE + 400)
            result = await call_openai(messages, max_tokens=max_tokens)
            if not result.text or len(result.text) < 200:
                raise RuntimeError(
                    f"resposta curta demais ({len(result.text)} chars)"
                )
            # Renderização de PDF é síncrona; roda em thread.
            await asyncio.to_thread(
                render_pdf,
                output_path=job.output_path,
                process=job.process,
                doc=job.doc,
                body_text=result.text,
            )
            elapsed = time.time() - t0
            return JobOutcome(
                job=job,
                status="OK",
                tokens_in=result.tokens_in,
                tokens_out=result.tokens_out,
                elapsed=elapsed,
            )
        except Exception as e:
            # Se o PDF foi criado parcialmente, apaga pra não mascarar
            if job.output_path.exists():
                try:
                    job.output_path.unlink()
                except OSError:
                    pass
            return JobOutcome(
                job=job,
                status="ERR",
                message=f"{type(e).__name__}: {e}",
                elapsed=time.time() - t0,
            )


def format_size(path: Path) -> str:
    try:
        size_kb = path.stat().st_size / 1024
        return f"{size_kb:.1f}KB"
    except OSError:
        return "?KB"


async def main() -> int:
    jobs = build_jobs()
    print(
        f"[INFO] {len(jobs)} documentos previstos em "
        f"{len(PROCESSES)} processos/casos. Saída: {OUTPUT_DIR}"
    )
    print(f"[INFO] Modelo: {OPENAI_MODEL} — concorrência: {MAX_CONCURRENCY}")

    sem = asyncio.Semaphore(MAX_CONCURRENCY)
    t_start = time.time()

    tasks = [asyncio.create_task(process_job(j, sem)) for j in jobs]
    outcomes: list[JobOutcome] = []
    for coro in asyncio.as_completed(tasks):
        out: JobOutcome = await coro
        outcomes.append(out)
        filename = out.job.output_path.name
        if out.status == "OK":
            size = format_size(out.job.output_path)
            print(
                f"[OK]   {filename} ({size}) "
                f"— {out.tokens_in}→{out.tokens_out} tok, {out.elapsed:.1f}s"
            )
        elif out.status == "SKIP":
            size = format_size(out.job.output_path)
            print(f"[SKIP] {filename} ({size}) — {out.message}")
        else:
            print(f"[ERR]  {filename} — {out.message}")

    # ─── Sumário ────────────────────────────────────────────────────
    elapsed_total = time.time() - t_start
    n_ok = sum(1 for o in outcomes if o.status == "OK")
    n_skip = sum(1 for o in outcomes if o.status == "SKIP")
    n_err = sum(1 for o in outcomes if o.status == "ERR")
    tok_in = sum(o.tokens_in for o in outcomes)
    tok_out = sum(o.tokens_out for o in outcomes)
    cost = (tok_in / 1_000_000) * PRICE_IN_PER_MTOK + \
           (tok_out / 1_000_000) * PRICE_OUT_PER_MTOK

    print("")
    print("═" * 64)
    print(f"Total:        {len(outcomes)} docs")
    print(f"OK:           {n_ok}")
    print(f"Skip:         {n_skip}")
    print(f"Erros:        {n_err}")
    print(f"Tokens in:    {tok_in:,}")
    print(f"Tokens out:   {tok_out:,}")
    print(f"Custo aprox:  US$ {cost:.4f}")
    print(f"Tempo total:  {elapsed_total:.1f}s ({elapsed_total/60:.1f} min)")
    print("═" * 64)

    if n_err:
        print("\nErros detalhados:")
        for o in outcomes:
            if o.status == "ERR":
                print(f"  - {o.job.output_path.name}: {o.message}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
