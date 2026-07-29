"""
Seed de jurisprudência pública no acervuz.ia.

Lê os TXTs em `data/demo/jurisprudencia/` e faz upload via
`/api/documents/upload` com metadata consistente:

- client_name = "Jurisprudência Pública"
- case_number = número do acórdão extraído do cabeçalho
- doc_type    = "Acórdão STJ" ou "Acórdão TST/TRT"
- tags        = ["jurisprudencia", "fonte:huggingface", tema, tribunal]

O conteúdo dos TXTs vem do seed construído a partir dos datasets
`celsowm/jurisprudencias_stj` e `celsowm/jurisprudencias_trt1` no
HuggingFace.

Pré-requisitos:
  1. Backend rodando em http://localhost:8000
  2. TXTs em data/demo/jurisprudencia/
  3. Admin seedado (admin@acervus.local / admin123)

Uso:
  python seed_jurisprudencia.py              # envia os TXTs
  python seed_jurisprudencia.py --dry-run    # mostra o que faria
  python seed_jurisprudencia.py --limit 10   # manda só os N primeiros
"""

from __future__ import annotations

import argparse
import asyncio
import os
import re
import sys
import time
from pathlib import Path

import httpx


BACKEND = os.environ.get("ACERVUZ_BACKEND", "http://localhost:8000")
ADMIN_EMAIL = os.environ.get("ACERVUZ_ADMIN_EMAIL", "admin@acervus.local")
ADMIN_PASSWORD = os.environ.get("ACERVUZ_ADMIN_PASSWORD", "admin123")
TXT_DIR = Path(__file__).resolve().parents[2] / "data" / "demo" / "jurisprudencia"
CLIENT_NAME = "Jurisprudência Pública"


def parse_metadata(text: str) -> dict:
    """Parse header fields (key: value before the first blank line) of a TXT."""
    meta = {}
    for line in text.splitlines():
        line = line.rstrip()
        if not line:
            break
        m = re.match(r"^([A-ZÁÉÍÓÚÃÕÇ()\s]+?):\s*(.*)$", line)
        if m:
            key = m.group(1).strip().lower()
            meta[key] = m.group(2).strip()
    return meta


def infer_doc_type(meta: dict) -> str:
    tribunal = meta.get("tribunal", "")
    if "STJ" in tribunal:
        return "Acórdão STJ"
    if "TRT" in tribunal:
        return "Acórdão TRT"
    if "TST" in tribunal:
        return "Acórdão TST"
    return "Jurisprudência"


def infer_tribunal_tag(meta: dict) -> str:
    tribunal = meta.get("tribunal", "")
    if "STJ" in tribunal:
        return "tribunal:stj"
    if "TRT 1" in tribunal or "TRT1" in tribunal:
        return "tribunal:trt1"
    if "TRT" in tribunal:
        return "tribunal:trt"
    if "TST" in tribunal:
        return "tribunal:tst"
    return "tribunal:outro"


def extract_tags(meta: dict) -> list[str]:
    tags_raw = meta.get("tema(s)", "") or meta.get("tema", "")
    parts = [t.strip() for t in tags_raw.split(",") if t.strip()]
    # Always add fonte tag
    fonte = "fonte:huggingface"
    if fonte not in parts:
        parts.append(fonte)
    tribunal_tag = infer_tribunal_tag(meta)
    if tribunal_tag not in parts:
        parts.append(tribunal_tag)
    return parts


def extract_case_number(meta: dict) -> str:
    num = meta.get("número", "") or meta.get("numero", "")
    if num and num != "—":
        return num
    ident = meta.get("identificação", "") or meta.get("identificacao", "")
    return ident or ""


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
    txt_path: Path,
    client_name: str,
    case_number: str,
    doc_type: str,
    tags: list[str],
    retries: int = 3,
) -> tuple[bool, str]:
    params = {
        "client_name": client_name,
        "case_number": case_number,
        "doc_type": doc_type,
        "tags": ",".join(tags),
    }
    headers = {"Authorization": f"Bearer {token}"}
    data = txt_path.read_bytes()
    last_err = ""
    for attempt in range(retries):
        try:
            files = {"file": (txt_path.name, data, "text/plain")}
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
                return True, "duplicado (já existe)"
            last_err = f"HTTP {resp.status_code}: {resp.text[:200]}"
        except (httpx.ReadError, httpx.ConnectError, httpx.ConnectTimeout,
                httpx.ReadTimeout, httpx.RemoteProtocolError) as e:
            last_err = f"{type(e).__name__}: {e}"
        # Backoff
        await asyncio.sleep(0.5 * (2 ** attempt))
    return False, f"[após {retries} tentativas] {last_err}"


async def run(dry_run: bool, limit: int | None) -> int:
    print(f"→ Backend: {BACKEND}")
    print(f"→ TXT dir: {TXT_DIR}")

    if not TXT_DIR.is_dir():
        print(f"[ERRO] diretório não encontrado: {TXT_DIR}")
        return 2

    files = sorted(TXT_DIR.glob("*.txt"))
    if limit is not None:
        files = files[:limit]
    print(f"→ TXTs encontrados: {len(files)}\n")

    if not files:
        return 0

    async with httpx.AsyncClient() as client:
        if not dry_run:
            try:
                token = await login(client)
                print(f"[OK] login como {ADMIN_EMAIL}\n")
            except httpx.HTTPError as e:
                print(f"[ERRO] falha no login: {e}")
                return 3
        else:
            token = "dry-run"

        ok = duplicated = failed = 0
        t0 = time.time()
        sem = asyncio.Semaphore(2)

        async def upload_one(txt_path: Path) -> None:
            nonlocal ok, duplicated, failed
            text = txt_path.read_text(encoding="utf-8")
            meta = parse_metadata(text)
            doc_type = infer_doc_type(meta)
            case_number = extract_case_number(meta)
            tags = extract_tags(meta)

            if dry_run:
                print(f"[DRY] {txt_path.name} "
                      f"case={case_number!r} type={doc_type!r} tags={tags}")
                ok += 1
                return

            async with sem:
                try:
                    ok_status, msg = await upload_doc(
                        client, token, txt_path,
                        client_name=CLIENT_NAME,
                        case_number=case_number,
                        doc_type=doc_type,
                        tags=tags,
                    )
                except Exception as e:  # noqa: BLE001 — blanket to avoid gather cancel
                    ok_status, msg = False, f"{type(e).__name__}: {e}"
            status_str = "[OK]" if ok_status else "[ERR]"
            if "duplicado" in msg:
                duplicated += 1
            elif ok_status:
                ok += 1
            else:
                failed += 1
            idx = ok + duplicated + failed
            if idx % 25 == 0 or not ok_status:
                print(f"{status_str} [{idx:>3}] {txt_path.name} — {msg}", flush=True)

        # return_exceptions=True so one failure never cancels the rest
        await asyncio.gather(
            *(upload_one(p) for p in files),
            return_exceptions=True,
        )

        dt = time.time() - t0
        print()
        print("─" * 60)
        print(f"Enviados (novos):  {ok}")
        print(f"Duplicados (409):  {duplicated}")
        print(f"Falhas:            {failed}")
        print(f"Tempo total:       {dt:.1f}s  ({dt/max(len(files),1):.2f}s/doc)")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description="Seed de jurisprudência pública no acervuz.ia")
    ap.add_argument("--dry-run", action="store_true",
                    help="só mostra o que faria, sem enviar")
    ap.add_argument("--limit", type=int, default=None,
                    help="enviar apenas os N primeiros TXTs (debug)")
    args = ap.parse_args()

    exit_code = asyncio.run(run(args.dry_run, args.limit))
    sys.exit(exit_code)
