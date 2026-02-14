# Quick Start Guide

## Installation (5 minutes)

### Step 1: Install Ollama

**Linux/macOS:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
Download installer from https://ollama.ai/download

### Step 2: Download an AI Model

```bash
ollama pull llama3.2
```

This downloads ~2GB. Wait for completion.

### Step 3: Install Python Dependencies

```bash
pip install PyQt6 requests
```

## Running the Application

### Step 1: Start Ollama (if not running)

```bash
ollama serve
```

Leave this terminal open.

### Step 2: Run Vocabulary Builder

In a new terminal:
```bash
python vocabulary_builder.py
```

### Step 3: Process Your Vocabulary

1. Click **"Load File"** → select `test_mixed_vocab.txt` (or your own file)
   - The app will automatically filter out English words and numbers
2. Verify language is set to **"Greek (el)"** (select BEFORE loading for best results)
3. Click **"Update Ollama Model List"** to see available models
4. Select **"llama3.2"** from dropdown
5. Click **"Start Processing"**
   - Click **"Stop Processing"** if you need to halt early
6. Wait for green status indicator
7. **Optional**: Select multiple rows (Ctrl+Click) and click **"🔄 Regenerate Selected Rows"**
8. Click **"Save CSV File"**
   - Default location: `output/` folder
   - Default name: `[filename]_AI.csv`
9. Open the CSV in Excel or any spreadsheet program

## Creating Your Own Vocabulary File

Create a plain text file (`.txt`) with vocabulary. **The app extracts only target language words** from each line, removing English, numbers, and extra content automatically.

**All these formats work:**
```
γεια σου
γεια σου - hello
hello - γεια σου  
123 καλημέρα 456
ευχαριστώ (thank you)
good morning καλημέρα
```

**Result after loading (Greek):**
```
γεια σου
γεια σου
γεια σου
καλημέρα
ευχαριστώ
καλημέρα
```

No special formatting needed - the app handles the cleaning!

## Tips

- **Smart Extraction**: Load files with translations included! App extracts only target language per line
- **Flexible Format**: Mix Greek and English on same line - app separates them automatically
- **Language First**: Select target language BEFORE loading file for best extraction
- **Processing Time**: ~10 seconds per word with llama3.2
- **Stop Anytime**: Click "Stop Processing" to halt a long batch
- **Multi-Select**: Ctrl+Click or Shift+Click to select multiple rows, then regenerate all at once
- **Edit Cells**: Click any cell to manually correct AI output
- **Output Folder**: CSV saves to `output/` subfolder automatically
- **Choose Delimiter**: Pipe `|` works best for data containing commas

## Common Issues

**"Could not connect to Ollama"**
→ Run `ollama serve` in a terminal

**"No models found"**
→ Run `ollama pull llama3.2`

**Slow performance**
→ Try smaller model: `ollama pull phi3`

## Next Steps

- Try different languages (Spanish, French, etc.)
- Export to different delimiter formats
- Import CSV into flashcard apps (Anki, Quizlet)
- Manually add image descriptions in columns 5-6

Enjoy building your vocabulary! 🎓
