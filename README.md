# Vocabulary Builder with Ollama AI

A PyQt6-based GUI application for building vocabulary spreadsheets with AI-powered definitions, pronunciations, and grammar notes using Ollama.

## Features

- **Smart In-Line Extraction**: Extracts ONLY target language words from each line, automatically removing English translations, numbers, and extraneous content
- **Flexible Input Format**: Load files with mixed content - the app extracts what you need
- **One Entry Per Line**: Each line results in one clean vocabulary entry
- **Multi-language Support**: Greek, Spanish, French, German, Italian, Portuguese, Russian, Japanese, Chinese, Korean, Arabic, Hindi
- **Dialect Selection**: Choose specific dialects for pronunciation and mnemonics (e.g., Modern/Koine/Ancient Greek, European/Latin American Spanish, French/Canadian French, etc.)
- **Lexiconic Mode**: Convert bare dictionary forms to common form with definite article (e.g., Greek "βασιλεύς" → "ὁ βασιλεύς") with a simple checkbox (default disabled)
- **AI-Powered Processing**: Uses Ollama local AI models to generate:
  - Definitions/translations
  - English pronunciation guides (dialect-specific)
  - IPA pronunciation notation (dialect-specific)
  - Basic grammar notes
  - Mnemonics tailored to selected dialect
- **Multi-Row Processing**: Select and regenerate multiple rows simultaneously
- **Stop Processing Control**: Stop long-running AI processing at any time
- **Smart CSV Export**: Automatically saves to output subdirectory with _AI suffix
- **Customizable Delimiters**: Pipe, comma, semicolon, colon
- **Interactive Table**: Edit and regenerate individual or multiple entries
- **Batch Processing**: Process entire vocabulary lists automatically

## Prerequisites

1. **Python 3.8+**
2. **Ollama** - Install from [https://ollama.ai](https://ollama.ai)
3. **At least one Ollama model** - Recommended models:
   - `llama3.2` (default, good balance)
   - `llama3.1` (larger, more accurate)
   - `mistral` (fast, efficient)
   - `phi3` (compact, quick)

## Installation

### 1. Install Ollama

**Linux/macOS:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
Download from [https://ollama.ai/download](https://ollama.ai/download)

### 2. Pull an Ollama Model

```bash
# Pull the recommended model (choose one)
ollama pull llama3.2
# or
ollama pull mistral
# or
ollama pull phi3
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install PyQt6>=6.6.0 requests>=2.31.0
```

## Usage

### 1. Start Ollama Service

Make sure Ollama is running before starting the application:

```bash
ollama serve
```

(This should start automatically on most systems, but run it manually if needed)

### 2. Run the Application

```bash
python vocabulary_builder.py
```

Or make it executable:
```bash
chmod +x vocabulary_builder.py
./vocabulary_builder.py
```

### 3. Prepare Your Vocabulary File

Create a text file with vocabulary words or phrases. **The application now extracts ONLY target language words from each line**, removing everything else.

**Flexible Input Formats - All Work!**

```
γεια σου - hello
καλημέρα (good morning)  
good evening - καλησπέρα
456 ευχαριστώ thank you 789
παρακαλώ please
pure english line          ← will be filtered out
12345                      ← will be filtered out
```

**After loading with Greek selected, you get:**
```
γεια σου
καλημέρα
καλησπέρα
ευχαριστώ
παρακαλώ
```

**What Gets Extracted:**
- ✅ Target language words and phrases
- ✅ Proper spacing and punctuation within phrases
- ✅ One clean entry per line

**What Gets Removed:**
- ❌ English words (for non-Latin languages)
- ❌ Numbers and numeric values
- ❌ Lines without any target language content
- ❌ Extra content on the same line

**Pro Tip**: You can now load vocabulary lists that include translations or notes - the app automatically extracts just what you need!

### 4. Using the Application

1. **Load File**: Click "Load File" and select your vocabulary text file
   - The app will show how many words were loaded and how many were filtered
2. **Select Language**: Choose the source language (default: Greek)
   - **Important**: Select language BEFORE loading file for proper filtering
   - Then choose a **dialect** from the Dialect dropdown (when available) to customize pronunciation and mnemonics for your specific language variant
3. **Enable Lexiconic Mode (optional)**:
   - If your vocabulary contains bare dictionary forms (e.g., Greek λέξη without article), check the **"Lexiconic"** checkbox
   - The AI will then convert each word to its common form with the definite article (when applicable), replacing the original in column 0 (e.g., "βασιλεύς" → "ὁ βασιλεύς")
   - This feature works with all languages that use definite articles (Greek, Spanish, French, German, Italian, Portuguese)
4. **Select AI Model**: Choose from available Ollama models or click "Update Ollama Model List"
5. **Start Processing**: Click "Start Processing" to begin AI enrichment
6. **Stop if Needed**: Click "Stop Processing" to halt processing at any time
7. **Monitor Progress**: Watch the status indicator (Yellow=Ready, Red=Processing, Green=Done)
8. **Edit if Needed**: Click any cell to manually edit
9. **Regenerate**: Select one or more rows (Ctrl+Click or Shift+Click) and click "🔄 Regenerate Selected Rows"
10. **Save CSV**: Click "Save CSV File"
    - Default location: `output/` subdirectory next to input file
    - Default name: `[original_filename]_AI.csv`

## CSV Output Columns

1. **Reference Text** - Original word/phrase (if Lexiconic mode is **enabled**, this will be transformed to the common form with definite article, e.g., "βασιλεύς" → "ὁ βασιλεύς")
2. **Definition/Translation** - English meaning
3. **Pronunciation (English)** - Simplified phonetic spelling (dialect-specific)
4. **IPA Pronunciation** - International Phonetic Alphabet notation (dialect-specific)
5. **Image Description** - Optional (empty by default)
6. **Image Filename** - Optional (empty by default)
7. **Basic Grammar** - Part of speech, gender, etc.
8. **Mnemonics** - Memory aids tailored to selected dialect's pronunciation

## Delimiter Options

- **Pipe `|`** (default) - Best for data with commas
- **Comma `,`** - Standard CSV format
- **Semicolon `;`** - Common in European locales
- **Colon `:`** - Alternative delimiter

## Dialect Options

The Dialect dropdown adapts based on your selected language, allowing you to specify regional pronunciation variations:

**Greek (el)**
- Modern Greek (default)
- Koine Greek (Biblical/Ancient)
- Ancient Greek (Classical)
- Erasmian Greek (Biblical/Reformed)
- Cypriot Greek

**English (en)**
- US English (default)
- British English
- Australian English
- Canadian English

**Spanish (es)**
- European Spanish (default)
- Mexican Spanish
- Rioplatense Spanish (Argentina/Uruguay)
- Colombian Spanish
- Chilean Spanish
- Caribbean Spanish
- US Latino Spanish

**French (fr)**
- European French (default)
- Canadian French (Québec)
- African French
- Swiss French
- Belgian French

**German (de)**
- Standard German (default)
- Austrian German
- Swiss German
- Bavarian German

**Italian (it)**
- Standard Italian (default)
- Tuscan Italian
- Roman Italian
- Neapolitan Italian

**Portuguese (pt)**
- European Portuguese (default)
- Brazilian Portuguese
- African Portuguese
- Mozambican Portuguese

**Note**: Dialect selection affects both the English pronunciation guide and the mnemonic generation, ensuring they match the pronunciation conventions of your chosen variant.

## Troubleshooting

### "Could not connect to Ollama"

**Solution:**
```bash
# Check if Ollama is running
ollama list

# Start Ollama service
ollama serve
```

### "No Ollama models found"

**Solution:**
```bash
# Pull a model
ollama pull llama3.2
```

### Slow Processing

**Solutions:**
- Use a smaller model like `phi3` or `mistral`
- Process fewer words at a time
- Ensure your system has adequate RAM (8GB+ recommended)

### Poor Quality Results

**Solutions:**
- Try a larger model like `llama3.1`
- Regenerate specific rows with issues
- Manually edit incorrect entries in the table

## Advanced Usage

### Custom Ollama URL

If running Ollama on a different host/port, edit line 38 in `vocabulary_builder.py`:

```python
def __init__(self, words: List[str], language: str, model: str, ollama_url: str = "http://localhost:11434"):
```

Change `http://localhost:11434` to your Ollama URL.

### Adding More Languages

Edit the `language_combo` population in `init_ui()` (around line 127) and the `language_names` dict in `process_word()` (around line 75).

## Performance Tips

- **Language Selection**: Always select the target language BEFORE loading the file for accurate filtering
- **Mixed Files**: You can use files with mixed content (Greek + English + numbers) - the app will filter automatically
- **Stop Processing**: Use "Stop Processing" button if you need to halt a long-running batch
- **Multi-Select**: Hold Ctrl (Cmd on Mac) to select multiple individual rows, or Shift to select a range
- **Output Location**: Files are saved to an `output/` subdirectory by default for better organization
- **Batch Size**: Processing 50-100 words takes 5-15 minutes depending on model
- **Model Choice**: 
  - `phi3` - Fastest, good for simple vocabulary
  - `llama3.2` - Balanced speed and quality
  - `llama3.1` - Best quality, slower
- **Hardware**: GPU acceleration significantly speeds up Ollama

## Example Workflow

1. Create `spanish_vocab.txt`:
```
hola
adiós
gracias
por favor
agua
pan
casa
```

2. Run application and load file
3. Select "Spanish (es)" language
4. Select "llama3.2" model
5. Click "Start Processing"
6. Wait for completion (green indicator)
7. Save as CSV with pipe delimiter
8. Import into Anki, Quizlet, or your flashcard app

## License

MIT License - feel free to modify and distribute

## Contributing

This is a standalone script. Feel free to enhance it with:
- Image generation integration
- Audio pronunciation
- Example sentences
- More language options
- Export to other formats (JSON, Anki, etc.)
