"""
Seed do acervo demo no acervuz.ia.

Itera o blueprint.py e envia os 52 PDFs gerados (em data/demo/pdfs/) pelo
endpoint /api/documents/upload do backend, com metadata estruturada
(client_name, case_number, doc_type, tags).

Pré-requisitos:
  1. Backend rodando em http://localhost:8000
  2. PDFs gerados em /data/demo/pdfs/ (via generate_docs.py)
  3. Admin seedado (admin@acervus.local / admin123)

Uso:
  python seed_demo.py              # só envia os docs
  python seed_demo.py --reset      # limpa DB + OpenSearch antes de enviar
  python seed_demo.py --dry-run    # mostra o que faria sem enviar
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
import time
from pathlib import Path

import httpx

# Permite importar blueprint quando rodado direto do diretório
sys.path.insert(0, str(Path(__file__).parent))
from blueprint import PROCESSES, FIRM, get_client, total_docs  # noqa: E402


BACKEND = os.environ.get("ACERVUZ_BACKEND", "http://localhost:8000")
ADMIN_EMAIL = os.environ.get("ACERVUZ_ADMIN_EMAIL", "admin@acervus.local")
ADMIN_PASSWORD = os.environ.get("ACERVUZ_ADMIN_PASSWORD", "admin123")
# Basic auth do Caddy (formato "user:pass") — quando seedando pra
# instância pública atrás de proxy com basic auth (ex: demo:acervuz2026).
BASIC_AUTH_RAW = os.environ.get("ACERVUZ_BASIC_AUTH")
BASIC_AUTH: tuple[str, str] | None = (
    tuple(BASIC_AUTH_RAW.split(":", 1))  # type: ignore[assignment]
    if BASIC_AUTH_RAW and ":" in BASIC_AUTH_RAW
    else None
)
# Filtro opcional por slug de processo (ex: "P11,P12,P13") — pula os demais.
ONLY_PROCESSES = {
    s.strip() for s in os.environ.get("ACERVUZ_ONLY_PROCESSES", "").split(",") if s.strip()
}
PDF_DIR = Path(__file__).resolve().parents[2] / "data" / "demo" / "pdfs"

DOC_TYPE_LABELS = {
    "peticao_inicial": "Petição Inicial",
    "contestacao": "Contestação",
    "replica": "Réplica",
    "ata_audiencia": "Ata de Audiência",
    "sentenca": "Sentença",
    "recurso_ordinario": "Recurso Ordinário",
    "acordao_trt": "Acórdão",
    "recurso_revista": "Recurso de Revista",
    "contrarrazoes": "Contrarrazões",
    "laudo_pericial": "Laudo Pericial",
    "proposta_tac": "Proposta de TAC",
    "contestacao_laudo": "Impugnação a Laudo",
    "contrato": "Contrato",
    "parecer": "Parecer Jurídico",
    "notificacao": "Notificação Extrajudicial",
    "termo_acordo": "Termo de Acordo",
    "apelacao": "Apelação",
    "aditivo": "Aditivo Contratual",
}


# ─── HTTP helpers ───────────────────────────────────────────────────────────

async def login(client: httpx.AsyncClient) -> str:
    resp = await client.post(
        f"{BACKEND}/api/auth/login",
        data={"username": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


async def upload_doc(
    client: httpx.AsyncClient,
    token: str,
    pdf_path: Path,
    client_name: str,
    case_number: str,
    doc_type: str,
    tags: list[str],
) -> tuple[bool, str]:
    params = {
        "client_name": client_name,
        "case_number": case_number,
        "doc_type": doc_type,
        "tags": ",".join(tags),
    }
    headers = {"Authorization": f"Bearer {token}"}
    with pdf_path.open("rb") as fh:
        files = {"file": (pdf_path.name, fh, "application/pdf")}
        resp = await client.post(
            f"{BACKEND}/api/documents/upload",
            params=params,
            headers=headers,
            files=files,
            timeout=60.0,
        )
    if resp.status_code == 201:
        return True, f"id={resp.json().get('id')}"
    if resp.status_code == 409:
        return True, "ja existe (duplicate hash)"
    return False, f"HTTP {resp.status_code}: {resp.text[:200]}"


# ─── Reset helpers ──────────────────────────────────────────────────────────

async def reset_state(client: httpx.AsyncClient, token: str) -> None:
    """Apaga todos os documentos via endpoint DELETE individualmente.

    Se não houver endpoint de bulk delete, itera a listagem e apaga um a um.
    """
    print("[RESET] consultando documentos existentes...")
    headers = {"Authorization": f"Bearer {token}"}
    page = 1
    all_ids: list[int] = []
    while True:
        resp = await client.get(
            f"{BACKEND}/api/documents",
            params={"page": page, "per_page": 100},
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()
        items = data.get("items") or data.get("documents") or []
        if not items:
            break
        all_ids.extend(d["id"] for d in items)
        if len(items) < 100:
            break
        page += 1

    print(f"[RESET] apagando {len(all_ids)} documento(s) anteriores...")
    for doc_id in all_ids:
        try:
            await client.delete(
                f"{BACKEND}/api/documents/{doc_id}",
                headers=headers,
                timeout=10.0,
            )
        except Exception as e:
            print(f"[RESET] falha ao apagar id={doc_id}: {e}")


# ─── Main ────────────────────────────────────────────────────────────────────

async def run(reset: bool, dry_run: bool) -> int:
    expected = total_docs()
    print(f"→ Backend: {BACKEND}")
    print(f"→ Diretório de PDFs: {PDF_DIR}")
    print(f"→ Total esperado: {expected} documentos\n")

    if not PDF_DIR.is_dir():
        print(f"[ERRO] diretório de PDFs não encontrado: {PDF_DIR}")
        return 2

    existing_pdfs = {p.name for p in PDF_DIR.glob("*.pdf")}
    missing_pdfs = []

    async with httpx.AsyncClient(auth=BASIC_AUTH) as client:
        if not dry_run:
            try:
                token = await login(client)
                print(f"[OK] login como {ADMIN_EMAIL}\n")
            except httpx.HTTPError as e:
                print(f"[ERRO] falha no login: {e}")
                return 3
            if reset:
                await reset_state(client, token)
                print()
        else:
            token = "dry-run"

        ok = skipped = failed = 0
        t0 = time.time()

        for proc in PROCESSES:
            if ONLY_PROCESSES and proc.slug not in ONLY_PROCESSES:
                continue
            cli = get_client(proc.cliente_slug)
            for doc in proc.docs:
                filename = f"{proc.slug}_{doc.sequence:02d}_{doc.tipo}.pdf"
                pdf_path = PDF_DIR / filename
                doc_label = DOC_TYPE_LABELS.get(doc.tipo, doc.tipo)
                tags_full = list(doc.tags) + [
                    f"cliente:{cli.slug}",
                    f"processo:{proc.slug}",
                    f"natureza:{proc.natureza}",
                    f"polo:{proc.polo_escritorio}",
                ]

                if filename not in existing_pdfs:
                    missing_pdfs.append(filename)
                    print(f"[MISS] {filename}")
                    skipped += 1
                    continue

                if dry_run:
                    print(f"[DRY] {filename} — cliente={cli.nome_legal!r} "
                          f"cnj={proc.case_number} tipo={doc_label!r} "
                          f"tags={tags_full}")
                    ok += 1
                    continue

                ok_status, msg = await upload_doc(
                    client, token, pdf_path,
                    client_name=cli.nome_legal,
                    case_number=proc.case_number,
                    doc_type=doc_label,
                    tags=tags_full,
                )
                status = "[OK]" if ok_status else "[ERR]"
                print(f"{status} {filename} — {msg}")
                if ok_status:
                    ok += 1
                else:
                    failed += 1

        dt = time.time() - t0
        print()
        print("─" * 60)
        print(f"Enviados com sucesso: {ok}")
        print(f"Pulados (PDF ausente): {skipped}")
        print(f"Falhas: {failed}")
        print(f"Tempo: {dt:.1f}s")
        if missing_pdfs:
            print(f"\nPDFs faltando ({len(missing_pdfs)}):")
            for name in missing_pdfs:
                print(f"  - {name}")

    return 0 if failed == 0 and not missing_pdfs else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Seed do acervo demo acervuz.ia")
    ap.add_argument("--reset", action="store_true",
                    help="apagar todos os documentos existentes antes do seed")
    ap.add_argument("--dry-run", action="store_true",
                    help="mostrar o que faria sem enviar")
    args = ap.parse_args()

    exit_code = asyncio.run(run(args.reset, args.dry_run))
    sys.exit(exit_code)
