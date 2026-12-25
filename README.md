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

Put your file into the `input` folder and run the script with the file name:

```bash
python3 ocr_mistral.py "invoice.pdf"
```

The result is saved as `output/invoice-DONE.md`. An existing result with the same name is overwritten.

## Good to know

- **Privacy:** Your file is uploaded to Mistral for processing.
- **Cost:** Mistral charges per page.
- Multi-page PDFs work; pages are separated by `---` in the result.
- Only the text is saved, not the images inside the document.

## License

[MIT](LICENSE)
