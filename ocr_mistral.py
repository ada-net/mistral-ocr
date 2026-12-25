"""Convert PDFs and images to Markdown with Mistral OCR.

Put your files into the input/ folder, then run:
    python3 ocr_mistral.py                 all new files in input/
    python3 ocr_mistral.py "invoice.pdf"   only this file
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
EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}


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


def process_file(file: Path, api_key: str) -> str:
    """Send one file to Mistral, save the result in output/ and return the text."""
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
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    print(f"Sending {file.name} to {MODEL} ...")
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read())
    except urllib.error.HTTPError as error:
        message = f"Error {error.code}: {error.read().decode('utf-8', 'replace')}"
        if error.code == 401:
            sys.exit(f"{message}\nThe API key was rejected. Please check MISTRAL_API_KEY.")
        raise RuntimeError(message) from error
    except OSError as error:  # no internet connection, timeout
        raise RuntimeError(f"Connection problem: {error}") from error

    pages = result.get("pages", [])
    text = "\n\n---\n\n".join(page.get("markdown", "") for page in pages)

    OUTPUT.mkdir(exist_ok=True)
    target = target_for(file)
    target.write_text(text, encoding="utf-8")

    print(f"Done: {len(pages)} page(s), model used: {result.get('model', '?')}")
    print(f"Saved to: {target}\n")
    return text


def target_for(file: Path) -> Path:
    return OUTPUT / f"{file.stem}-DONE.md"


def process_one(name: str) -> None:
    # Look in input/ first, otherwise treat the argument as a regular path
    file = INPUT / name
    if not file.is_file():
        file = Path(name)
    if not file.is_file():
        sys.exit(f"File not found: {name}  (also looked in {INPUT})")
    try:
        print(process_file(file, load_api_key()))
    except RuntimeError as error:
        sys.exit(str(error))


def process_all() -> None:
    files = []
    if INPUT.is_dir():
        files = sorted(f for f in INPUT.iterdir() if f.is_file() and not f.name.startswith("."))
    stems = [f.stem.lower() for f in files if f.suffix.lower() in EXTENSIONS]

    todo = []
    for file in files:
        if file.suffix.lower() not in EXTENSIONS:
            print(f"Skipped (unsupported file type): {file.name}")
        elif stems.count(file.stem.lower()) > 1:
            # scan.pdf and scan.png would both become scan-DONE.md
            print(f"Skipped (same name as another file, please rename): {file.name}")
        elif target_for(file).exists():
            print(f"Skipped (already done): {file.name}")
        else:
            todo.append(file)

    if not todo:
        print(f"No new files to process in {INPUT}")
        return

    api_key = load_api_key()
    failed = []
    for number, file in enumerate(todo, start=1):
        print(f"\n[{number}/{len(todo)}]")
        try:
            process_file(file, api_key)
        except RuntimeError as error:
            print(f"Failed: {file.name}\n{error}")
            failed.append(file.name)

    print(f"Finished: {len(todo) - len(failed)} succeeded, {len(failed)} failed")
    if failed:
        sys.exit("Failed files: " + ", ".join(failed))


def main() -> None:
    if len(sys.argv) > 2:
        sys.exit("Usage: python3 ocr_mistral.py [file]  (put file names with spaces in quotes)")
    if len(sys.argv) == 2:
        process_one(sys.argv[1])
    else:
        process_all()


if __name__ == "__main__":
    main()
