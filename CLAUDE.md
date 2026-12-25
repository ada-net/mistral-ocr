# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Zweck

Ein einzelnes Skript, `ocr_mistral.py`, zum Testen von Mistral OCR: Es schickt ein PDF oder Bild an die Mistral-API und speichert den erkannten Text als Markdown. Eingabedateien liegen in `input/`, Ergebnisse in `output/`. Beide Ordnerinhalte sowie `.env` und `Projektdokumentation.md` sind privat und per `.gitignore` ausgeschlossen, weil das Projekt öffentlich werden soll.

## Ausführen

```bash
python3 ocr_mistral.py "<datei.pdf|png|jpg>"
```

- Der Dateiname genügt: Das Skript sucht zuerst in `input/`, danach gilt das Argument als normaler Pfad.

- Dateinamen in Anführungszeichen setzen, sie enthalten oft Leerzeichen.
- Es gibt keinen Build, keinen Linter, keine Tests und keine zu installierenden Pakete. Das Skript nutzt nur die Python-Standardbibliothek (HTTP über `urllib`, nicht `requests` oder `mistralai`) und braucht Python 3.9+ (`str.removeprefix`).
- Jeder Lauf lädt die Datei zu Mistral (externer Dienst) hoch und ist ein echter API-Aufruf. Einen Testmodus gibt es nicht.

## API-Key

`lade_api_key()` sucht in dieser Reihenfolge:

1. Umgebungsvariable `MISTRAL_API_KEY`
2. Datei `.env` neben dem Skript (nicht im aktuellen Arbeitsordner), Zeile `MISTRAL_API_KEY=...`

Die Funktion fängt typische Stolperfallen ab: BOM am Dateianfang, `export `-Präfix, Anführungszeichen und eine von TextEdit versehentlich als RTF gespeicherte `.env`.

## Ablauf und Besonderheiten

- Die Datei wird als Base64-Data-URL direkt in der Anfrage an `/v1/ocr` mitgeschickt. PDFs gehen als `document_url`, alles andere als `image_url`. Der Dateityp wird nur an der Endung erkannt.
- Das Ergebnis landet als `output/<dateiname>-DONE.md`, Seiten sind durch `---` getrennt. Eine vorhandene Ergebnisdatei wird ohne Rückfrage überschrieben, auch wenn etwa `scan.pdf` und `scan.png` denselben Namen ergeben.
- Gespeichert wird nur der Markdown-Text der Seiten. Bilder im Dokument werden nicht angefordert, Verweise darauf im Markdown können deshalb ins Leere zeigen.
- Das Modell ist `mistral-ocr-latest` (Konstante `MODELL`), also ein Alias, der sich ändern kann. Das tatsächlich verwendete Modell gibt das Skript am Ende aus.
