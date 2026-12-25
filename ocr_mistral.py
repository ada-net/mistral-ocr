"""Convert PDFs and images to Markdown with Mistral OCR.

Usage:   python3 ocr_mistral.py <file.pdf|file.png|file.jpg>
Put the file into the input/ folder; the file name alone is enough.
Result:  output/<filename>-DONE.md
The API key is read from the .env file next to this script:
    MISTRAL_API_KEY=your-key
"""

import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

MODEL = "mistral-ocr-latest"
API_URL = "https://api.mistral.ai/v1/ocr"

PROJECT = Path(__file__).resolve().parent
INPUT = PROJECT / "input"
OUTPUT = PROJECT / "output"


def load_api_key() -> str:
    # 1st attempt: key passed directly in the terminal (no .env file needed)
    if os.environ.get("MISTRAL_API_KEY"):
        return os.environ["MISTRAL_API_KEY"].strip()

    # 2nd attempt: .env file next to the script
    env_file = PROJECT / ".env"
    if not env_file.exists():
        sys.exit(f"No .env file found. Looked here: {env_file}")
    try:
        content = env_file.read_text(encoding="utf-8-sig")
    except (PermissionError, OSError) as error:
        sys.exit(f"The .env file exists but cannot be read: {error}")
    for line in content.splitlines():
        line = line.strip().removeprefix("export ").strip()
        if line.startswith("MISTRAL_API_KEY"):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit(
        "The .env file was found but has no line 'MISTRAL_API_KEY=...'.\n"
        f"The file starts with: {content[:6]!r}  (if it says rtf, TextEdit saved it as RTF)"
    )


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 ocr_mistral.py <file>")

    # Look in input/ first, otherwise treat the argument as a regular path
    file = INPUT / sys.argv[1]
    if not file.is_file():
        file = Path(sys.argv[1])
    if not file.is_file():
        sys.exit(f"File not found: {sys.argv[1]}  (also looked in {INPUT})")

    mime = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
    data = base64.b64encode(file.read_bytes()).decode("ascii")
    data_url = f"data:{mime};base64,{data}"

    # PDFs are sent as "document_url", images as "image_url"
    if mime == "application/pdf":
        document = {"type": "document_url", "document_url": data_url}
    else:
        document = {"type": "image_url", "image_url": data_url}

    request = urllib.request.Request(
        API_URL,
        data=json.dumps({"model": MODEL, "document": document}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {load_api_key()}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    print(f"Sending {file.name} to {MODEL} ...")
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read())
    except urllib.error.HTTPError as error:
        sys.exit(f"Error {error.code}: {error.read().decode('utf-8', 'replace')}")

    pages = result.get("pages", [])
    text = "\n\n---\n\n".join(page.get("markdown", "") for page in pages)

    OUTPUT.mkdir(exist_ok=True)
    target = OUTPUT / f"{file.stem}-DONE.md"
    target.write_text(text, encoding="utf-8")

    print(f"Done: {len(pages)} page(s), model used: {result.get('model', '?')}")
    print(f"Saved to: {target}\n")
    print(text)


if __name__ == "__main__":
    main()
