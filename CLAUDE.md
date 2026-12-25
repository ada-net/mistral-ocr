# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

A single script, `ocr_mistral.py`, sends PDFs and images to the Mistral OCR API and saves the recognized text as Markdown. Input files go in `input/`, results in `output/`.

This repository is public. The contents of both folders, `.env` and `Projektdokumentation.md` (local notes) are private and excluded via `.gitignore`. Everything that is committed, including commit messages, is written in English.

## Running

```bash
python3 ocr_mistral.py                        # all new files in input/
python3 ocr_mistral.py "<file.pdf|png|jpg>"   # a single file
```

- Without an argument, files that already have a result, unsupported types and files sharing a name (`scan.pdf`, `scan.png`) are skipped. A failed file does not stop the others, except for a rejected API key (401).
- For a single file, the file name is enough: the script looks in `input/` first, then treats the argument as a regular path.
- Quote file names, they often contain spaces.
- There is no build, linter, test suite or package to install. The script uses only the Python standard library (HTTP via `urllib`, not `requests` or `mistralai`) and needs Python 3.9+ (`str.removeprefix`).
- Every run uploads the file to Mistral (external service) and is a real API call. There is no test mode.

## API key

`load_api_key()` looks in this order:

1. Environment variable `MISTRAL_API_KEY`
2. `.env` file next to the script (not in the current working directory), line `MISTRAL_API_KEY=...`

It handles common pitfalls: a BOM at the start of the file, an `export ` prefix and quotes. If no key line is found, the error message helps spot a `.env` that TextEdit saved as RTF.

## Behavior to know about

- The file is sent as a Base64 data URL inside the request to `/v1/ocr`. PDFs go as `document_url`, everything else as `image_url`. The file type is detected from the extension only.
- The result is saved as `output/<filename>-DONE.md`, with pages separated by `---`. In single-file mode an existing result is overwritten without asking, also when `scan.pdf` and `scan.png` lead to the same name.
- Only the Markdown text of the pages is saved. Images inside the document are not requested, so references to them in the Markdown may point nowhere.
- The model is `mistral-ocr-latest` (constant `MODEL`), an alias that can change. The script prints the model actually used at the end.
