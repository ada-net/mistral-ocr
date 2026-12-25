# Mistral OCR

Ein kleines Python-Skript, das PDFs und Bilder mit [Mistral OCR](https://docs.mistral.ai/) in Text umwandelt und als Markdown-Datei speichert. Es braucht keine Zusatzpakete, nur Python 3.9 oder neuer.

## Einrichten

1. Einen API-Key auf [console.mistral.ai](https://console.mistral.ai) erstellen.
2. Neben dem Skript eine reine Textdatei namens `.env` anlegen, mit dieser Zeile und dem eigenen Key:

   ```
   MISTRAL_API_KEY=dein-key
   ```

Die `.env` ist in der `.gitignore` eingetragen und darf nie veröffentlicht werden.

## Benutzen

Die Datei in den Ordner `input` legen und das Skript mit dem Dateinamen starten:

```bash
python3 ocr_mistral.py "Rechnung.pdf"
```

Das Ergebnis liegt danach in `output/Rechnung-DONE.md`. Ein vorhandenes Ergebnis mit demselben Namen wird überschrieben.

## Gut zu wissen

- **Datenschutz:** Die Datei wird zur Verarbeitung an Mistral hochgeladen.
- **Kosten:** Mistral rechnet pro Seite ab.
- Mehrseitige PDFs funktionieren, die Seiten sind im Ergebnis durch `---` getrennt.
- Gespeichert wird nur der Text, keine Bilder aus dem Dokument.
