# Vocabulary Builder - Help Guide

## Overview

Vocabulary Builder is a desktop application that uses artificial intelligence (Ollama) to automatically generate definitions, pronunciations, grammar notes, and mnemonics for vocabulary words from text files. It supports multiple languages and exports the results to CSV format.

---

## Getting Started

### Prerequisites

1. **Python 3.8+** must be installed on your system
2. **Ollama** must be installed and running locally
   - Download from: https://ollama.com
   - Start Ollama service before using this application
   - At least one language model must be installed (e.g., `llama3.2`, `mistral`)

### Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Ensure Ollama is running:
   ```bash
   ollama serve
   ```

3. Download a language model (if not already installed):
   ```bash
   ollama pull llama3.2
   ```

### Running the Application

```bash
python vocabulary_builder.py
```

---

## Using the Application

### 1. Loading Vocabulary

- Click **"Load File"** or select a file using the file input
- Supported format: Plain text files (.txt)
- Each vocabulary word/phrase should be on its own line
- The app will automatically filter words based on the selected language

### 2. Selecting Language and Dialect

Choose the target language from the dropdown menu. Supported languages:

- Greek (el)
- Spanish (es)
- French (fr)
- German (de)
- Italian (it)
- Portuguese (pt)
- Russian (ru)
- Japanese (ja)
- Chinese (zh)
- Korean (ko)
- Arabic (ar)
- Hindi (hi)

#### Selecting Dialect

After choosing a language, select the appropriate dialect from the **Dialect** dropdown (when available). The dialect options vary by language:

- **Greek**: Modern Greek (default), Koine Greek, Ancient Greek, Erasmian (Biblical) Greek, Cypriot Greek
- **English**: US English (default), British English, Australian English, Canadian English
- **Spanish**: European Spanish (default), Mexican Spanish, Rioplatense Spanish (Argentina/Uruguay), Colombian Spanish, Chilean Spanish, Caribbean Spanish, US Latino Spanish
- **French**: European French (default), Canadian French (Québec), African French, Swiss French, Belgian French
- **German**: Standard German (default), Austrian German, Swiss German, Bavarian German
- **Italian**: Standard Italian (default), Tuscan Italian, Roman Italian, Neapolitan Italian
- **Portuguese**: European Portuguese (default), Brazilian Portuguese, African Portuguese, Mozambican Portuguese

The dialect selection influences:
- Pronunciation guides (both English phonetic and IPA)
- Mnemonic generation (tailored to dialect-specific pronunciation)

For languages without specific dialect options, "Standard" is used by default.

### 3. Enabling Lexiconic Mode (Optional)

If your vocabulary consists of bare dictionary forms (e.g., Greek λέξη without the definite article), you can enable **Lexiconic mode** to have the AI convert each word to its common form with the appropriate definite article.

- Check the **"Lexiconic"** checkbox (located next to the Dialect dropdown)
- When enabled, the AI will add the definite article (if applicable) and use the nominative case for languages with case systems (e.g., Greek)
- The transformed form will **replace** the original word in the Reference Text column (column 0) during processing
- Example: Greek "βασιλεύς" → "ὁ βασιλεύς"
- Works with all languages that have definite articles: Greek, Spanish, French, German, Italian, Portuguese
- For languages without definite articles, or for non-nouns, the AI may leave this field empty (original word remains)
- **Disabled by default** (unchecked) for backward compatibility

**Note**: The original word is overwritten. If you need to preserve the original, make a backup of your input file.

### 5. Choosing AI Model

- Select a model from the dropdown or type a custom model name
- Click **"Update Ollama Model List"** to fetch available models from your local Ollama installation
- Recommended models: `llama3.2`, `llama3.1`, `mistral`, `phi3`

### 6. Processing Vocabulary

- Click **"Start Processing"** to begin AI processing
- The status indicator will turn red during processing
- Progress is shown in real-time as words are processed
- To stop processing, click **"Stop Processing"**

### 7. Regenerating Results

- Select one or more rows in the table
- Click **"🔄 Regenerate Selected Rows"** to reprocess specific words
- Useful for improving results or correcting errors

### 8. Saving Results

- Click **"Save CSV File"** to export the processed vocabulary
- Choose your preferred delimiter:
  - Pipe `|` (default)
  - Comma `,`
  - Semicolon `;`
  - Colon `:`
- Files are automatically saved to an `output` subdirectory relative to your input file

---

## CSV Output Format

The exported CSV contains the following columns:

1. **Reference Text (Word/Phrase)** - Original word from input file (if Lexiconic mode is enabled, this becomes the common form with definite article, e.g., "ὁ βασιλεύς")
2. **Definition/Translation** - English definition or translation
3. **Pronunciation (English)** - Simplified phonetic spelling appropriate for selected dialect
4. **IPA Pronunciation** - International Phonetic Alphabet notation appropriate for selected dialect
5. **Image Description** - Description for image generation (future feature)
6. **Image Filename** - Filename for generated image (future feature)
7. **Basic Grammar** - Part of speech, gender, etc.
8. **Mnemonics** - Memory aids tailored to the selected dialect's pronunciation

---

## Tips for Best Results

### Input File Preparation

- Put one vocabulary word or phrase per line
- Include only words in the target language (mixed languages will be filtered)
- Avoid overly long phrases (keep to single words or short expressions)
- Remove numbers, URLs, or irrelevant content

### Language Selection

- Make sure to select the correct language for your input file
- The app uses character set detection to identify target language words
- For Latin-based languages (Spanish, French, German, etc.), accented characters are properly recognized

### Model Choice

- Larger models (llama3.2, llama3.1) generally produce better results
- If you encounter poor quality output, try a different model
- Some models may require less specific prompts - the app is optimized for general instruction-following models

---

## Troubleshooting

### "Could not connect to Ollama"

- Ensure Ollama is running: `ollama serve`
- Check that Ollama is listening on `localhost:11434`
- Verify no firewall is blocking the connection

### "No words in target language found"

- Check that you've selected the correct language
- Verify your input file contains words in the target language
- Ensure the file encoding is UTF-8

### Poor quality AI responses

- Try a different model from the dropdown
- Make sure you have the latest version of the model: `ollama pull <model_name>`
- Check your Ollama installation and available memory

### Processing is slow

- Larger models take longer to process each word
- Consider using a smaller model for faster processing
- Processing happens sequentially to avoid overwhelming the AI

---

## File Structure

```
VocabBuilder/
├── vocabulary_builder.py  # Main application
├── requirements.txt       # Python dependencies
├── README.md             # Project README
├── help.md               # This help file
├── Input/                # Put your vocabulary files here (optional)
└── Output/               # Generated CSV files appear here (auto-created)
```

---

## Keyboard Shortcuts

Currently, the application uses standard keyboard navigation:
- `Ctrl+Q` / `Ctrl+W` - Exit application (standard OS shortcuts)
- `Tab` - Navigate between controls
- Arrow keys - Navigate table cells
- `Ctrl+A` - Select all rows in table (when focused on table)

---

## Support and Feedback

- **Issues**: Report bugs or request features on the project repository
- **Ollama Documentation**: https://ollama.com/docs
- **PyQt6 Documentation**: https://www.riverbankcomputing.com/static/Docs/PyQt6/

---

## About

Vocabulary Builder v1.0
Created with Python, PyQt6, and Ollama AI

This application helps language learners quickly build comprehensive vocabulary databases with AI-generated learning aids. All processing happens locally using your own Ollama installation, ensuring privacy and offline capability.

---

## License

See the project repository for license information.
