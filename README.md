# Mistral OCR

A small Python script that converts PDFs and images to text with [Mistral OCR](https://docs.mistral.ai/) and saves the result as a Markdown file. It needs no extra packages, just Python 3.9 or newer.

## Setup

1. Create an API key at [console.mistral.ai](https://console.mistral.ai).
2. Next to the script, create a plain text file named `.env` containing this line with your own key:

   ```
   MISTRAL_API_KEY=your-key
   ```

The `.env` file is listed in `.gitignore` and must never be published.

## Usage

Put your files (PDF, PNG or JPG) into the `input` folder and run:

```bash
python3 ocr_mistral.py
```

This processes all new files one after another. The result for `invoice.pdf` is saved as `output/invoice-DONE.md`. Files that already have a result are skipped.

To process a single file, add its name. An existing result is then overwritten:

```bash
python3 ocr_mistral.py "invoice.pdf"
```

## Good to know

- **Privacy:** Your file is uploaded to Mistral for processing.
- **Cost:** Mistral charges per page.
- Multi-page PDFs work; pages are separated by `---` in the result.
- Only the text is saved, not the images inside the document.

## License

[MIT](LICENSE)
