#!/usr/bin/env python3
"""
Herramienta para inventariar perfiles de influencers abiertos en pestanas de
Google Chrome (Instagram) y volcarlos a un Excel.

La logica esta partida a proposito:
  - Este script SOLO extrae texto crudo de forma robusta (parte determinista).
  - La clasificacion (vertical/subvertical) y la lectura del email la hace el
    LLM que ejecuta esta herramienta (Codex), leyendo el JSON crudo.

Subcomandos:
  windows                         Lista las ventanas de Chrome abiertas.
  extract --window N [--out P]    Extrae los perfiles de IG de la ventana N.
  write-xlsx --in J --out X       Escribe el Excel final desde un JSON clasificado.
"""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")

# Primer segmento de la URL que NO corresponde a un perfil de usuario.
RESERVED = {
    "", "p", "reel", "reels", "explore", "direct", "stories", "accounts",
    "about", "legal", "emails", "challenge", "oauth", "graphql", "ajax",
    "api", "developer", "web", "your_activity", "lite", "tv",
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def run_osascript(script_name, *args):
    """Ejecuta un .applescript del repo y devuelve stdout (str)."""
    path = os.path.join(HERE, script_name)
    cmd = ["osascript", path, *[str(a) for a in args]]
    try:
        out = subprocess.run(
            cmd, capture_output=True, text=True, timeout=120
        )
    except FileNotFoundError:
        sys.exit("ERROR: no se encontro 'osascript'. Esto solo corre en macOS.")
    if out.returncode != 0:
        msg = out.stderr.strip()
        hint = ""
        if "Not authorized" in msg or "-1743" in msg or "1743" in msg:
            hint = (
                "\nSUGERENCIA: macOS necesita permiso de Automatizacion. "
                "Ve a Ajustes del Sistema > Privacidad y seguridad > "
                "Automatizacion y permite que la app controle 'Google Chrome'."
            )
        sys.exit(f"ERROR al ejecutar {script_name}: {msg}{hint}")
    return out.stdout


def cmd_windows(_args):
    raw = run_osascript("list_windows.applescript")
    rows = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 4:
            parts += [""] * (4 - len(parts))
        idx, total, ig, title = parts[0], parts[1], parts[2], "\t".join(parts[3:])
        rows.append({"window": idx, "tabs": total, "instagram_tabs": ig,
                     "active_tab": title})

    if not rows:
        print("No se encontraron ventanas de Chrome abiertas.")
        return

    # Salida legible para que el LLM la muestre en el chat.
    print("Ventanas de Chrome abiertas:\n")
    print(f"{'#':>2}  {'Pestanas':>8}  {'Instagram':>9}  Pestana activa")
    print("-" * 70)
    for r in rows:
        title = (r["active_tab"] or "")[:45]
        print(f"{r['window']:>2}  {r['tabs']:>8}  {r['instagram_tabs']:>9}  {title}")
    # JSON tambien, por si el LLM lo prefiere parsear.
    print("\nJSON:", json.dumps(rows, ensure_ascii=False))


def is_profile_url(url):
    m = re.match(r"https?://(www\.)?instagram\.com/([^/?#]*)", url or "")
    if not m:
        return None
    handle = m.group(2)
    if handle.lower() in RESERVED:
        return None
    return handle


def cmd_extract(args):
    raw = run_osascript("extract_window.applescript", args.window)
    profiles = []
    seen = set()
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(base64.b64decode(line).decode("utf-8"))
        except Exception:
            continue
        handle = is_profile_url(obj.get("url", ""))
        if not handle or handle.lower() in seen:
            continue
        seen.add(handle.lower())
        blob = f"{obj.get('title','')}\n{obj.get('og_desc','')}\n{obj.get('header_text','')}"
        emails = sorted(set(EMAIL_RE.findall(blob)))
        profiles.append({
            "handle": f"@{handle}",
            "url": obj.get("url", ""),
            "title": obj.get("title", ""),
            "og_desc": obj.get("og_desc", ""),
            "header_text": obj.get("header_text", ""),
            "email_candidates": emails,
        })

    os.makedirs(DATA_DIR, exist_ok=True)
    out = args.out or os.path.join(
        DATA_DIR, f"raw_{datetime.now():%Y%m%d_%H%M%S}.json"
    )
    with open(out, "w", encoding="utf-8") as f:
        json.dump(profiles, f, ensure_ascii=False, indent=2)

    print(f"Extraidos {len(profiles)} perfiles de Instagram de la ventana "
          f"{args.window}.")
    print(f"JSON crudo guardado en: {out}")
    if not profiles:
        print("\nNota: 0 perfiles. Revisa que la ventana tenga pestanas de "
              "Instagram con perfiles abiertos y que este activado en Chrome "
              "'View > Developer > Allow JavaScript from Apple Events'.")


def cmd_write_xlsx(args):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
    except ImportError:
        sys.exit("Falta openpyxl. Instala con:  pip install -r requirements.txt")

    with open(args.infile, "r", encoding="utf-8") as f:
        rows = json.load(f)

    wb = Workbook()
    ws = wb.active
    ws.title = "Influencers"
    headers = ["Handle (@)", "Email", "Vertical", "Subvertical", "Notas", "URL"]
    ws.append(headers)
    header_font = Font(bold=True, color="FFFFFF")
    fill = PatternFill("solid", fgColor="4472C4")
    for c in ws[1]:
        c.font = header_font
        c.fill = fill

    for r in rows:
        ws.append([
            r.get("handle", ""),
            r.get("email", ""),
            r.get("vertical", ""),
            r.get("subvertical", ""),
            r.get("notes", ""),
            r.get("url", ""),
        ])

    widths = [22, 32, 18, 22, 40, 45]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[chr(64 + i)].width = w
    ws.freeze_panes = "A2"

    wb.save(args.out)
    print(f"Excel escrito en: {args.out}  ({len(rows)} filas)")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("windows", help="Lista las ventanas de Chrome abiertas.")

    pe = sub.add_parser("extract", help="Extrae perfiles de IG de una ventana.")
    pe.add_argument("--window", required=True, type=int,
                    help="Indice de ventana (ver subcomando 'windows').")
    pe.add_argument("--out", help="Ruta del JSON de salida (opcional).")

    pw = sub.add_parser("write-xlsx", help="Escribe el Excel final.")
    pw.add_argument("--in", dest="infile", required=True,
                    help="JSON clasificado (handle,email,vertical,subvertical,notes,url).")
    pw.add_argument("--out", required=True, help="Ruta del .xlsx de salida.")

    args = p.parse_args()
    {"windows": cmd_windows, "extract": cmd_extract,
     "write-xlsx": cmd_write_xlsx}[args.cmd](args)


if __name__ == "__main__":
    main()
