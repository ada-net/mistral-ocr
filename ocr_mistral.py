"""Mistral OCR testen.

Aufruf:  python3 ocr_mistral.py <datei.pdf|datei.png|datei.jpg>
Die Datei liegt im Ordner input/, es reicht der Dateiname ohne Ordner.
Ergebnis: output/<dateiname>-DONE.md
Der API-Key wird aus der Datei .env (neben diesem Skript) gelesen:
    MISTRAL_API_KEY=dein-key
"""

import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

MODELL = "mistral-ocr-latest"
API_URL = "https://api.mistral.ai/v1/ocr"

PROJEKT = Path(__file__).resolve().parent
INPUT = PROJEKT / "input"
OUTPUT = PROJEKT / "output"


def lade_api_key() -> str:
    # 1. Versuch: Key direkt im Terminal mitgegeben (ganz ohne .env-Datei)
    if os.environ.get("MISTRAL_API_KEY"):
        return os.environ["MISTRAL_API_KEY"].strip()

    # 2. Versuch: .env-Datei neben dem Skript
    env_datei = PROJEKT / ".env"
    if not env_datei.exists():
        sys.exit(f"Keine .env gefunden. Gesucht wurde hier: {env_datei}")
    try:
        inhalt = env_datei.read_text(encoding="utf-8-sig")
    except (PermissionError, OSError) as fehler:
        sys.exit(f"Die .env ist da, kann aber nicht gelesen werden: {fehler}")
    for zeile in inhalt.splitlines():
        zeile = zeile.strip().removeprefix("export ").strip()
        if zeile.startswith("MISTRAL_API_KEY"):
            return zeile.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit(
        "Die .env wurde gefunden, enthält aber keine Zeile 'MISTRAL_API_KEY=...'.\n"
        f"Die Datei beginnt mit: {inhalt[:6]!r}  (steht da rtf, ist es eine TextEdit-RTF-Datei)"
    )


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Aufruf: python3 ocr_mistral.py <datei>")

    # Zuerst im Ordner input/ suchen, sonst als normalen Dateipfad verstehen
    datei = INPUT / sys.argv[1]
    if not datei.is_file():
        datei = Path(sys.argv[1])
    if not datei.is_file():
        sys.exit(f"Datei nicht gefunden: {sys.argv[1]}  (gesucht auch in {INPUT})")

    mime = mimetypes.guess_type(datei.name)[0] or "application/octet-stream"
    daten = base64.b64encode(datei.read_bytes()).decode("ascii")
    data_url = f"data:{mime};base64,{daten}"

    # PDFs werden als "document_url" geschickt, Bilder als "image_url"
    if mime == "application/pdf":
        dokument = {"type": "document_url", "document_url": data_url}
    else:
        dokument = {"type": "image_url", "image_url": data_url}

    anfrage = urllib.request.Request(
        API_URL,
        data=json.dumps({"model": MODELL, "document": dokument}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {lade_api_key()}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    print(f"Schicke {datei.name} an {MODELL} ...")
    try:
        with urllib.request.urlopen(anfrage, timeout=180) as antwort:
            ergebnis = json.loads(antwort.read())
    except urllib.error.HTTPError as fehler:
        sys.exit(f"Fehler {fehler.code}: {fehler.read().decode('utf-8', 'replace')}")

    seiten = ergebnis.get("pages", [])
    text = "\n\n---\n\n".join(seite.get("markdown", "") for seite in seiten)

    OUTPUT.mkdir(exist_ok=True)
    ziel = OUTPUT / f"{datei.stem}-DONE.md"
    ziel.write_text(text, encoding="utf-8")

    print(f"Fertig: {len(seiten)} Seite(n), verwendetes Modell: {ergebnis.get('model', '?')}")
    print(f"Gespeichert in: {ziel}\n")
    print(text)


if __name__ == "__main__":
    main()
