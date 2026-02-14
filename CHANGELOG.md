# Vocabulary Builder - Update Changelog

## Version 2.1 - Enhanced Extraction

### 🎯 Enhanced Language Filtering with In-Line Extraction
**Major Improvement**: The application now extracts ONLY target language words from each line, even when mixed with English, numbers, or other content on the same line.

**What's New**:
- **Smart Word Extraction**: Removes English words, numbers, and unwanted content from the same line
- **One Entry Per Line**: Each line results in one clean vocabulary entry
- **Preserves Phrases**: Keeps target language phrases intact with proper spacing and punctuation

**Examples**:

Input line: `γεια σου - hello`
→ Extracted: `γεια σου`

Input line: `456 παρακαλώ please 789`
→ Extracted: `παρακαλώ`

Input line: `ευχαριστώ thank you very much`
→ Extracted: `ευχαριστώ`

Input line: `good evening - καλησπέρα`
→ Extracted: `καλησπέρα`

Input line: `καληνύχτα, goodnight, 123`
→ Extracted: `καληνύχτα`

Input line: `12345`
→ Filtered out (no target language content)

Input line: `hello world`
→ Filtered out (no target language content)

**Benefits**:
- **Flexible Input**: Use vocabulary lists with translations included
- **No Pre-Processing**: Don't need to clean up files before loading
- **Auto-Cleaning**: Automatically removes extraneous content
- **Preserves Context**: Keeps multi-word phrases together

---

## Version 2.0 - Major Features

### 1. ✨ Automatic Language Filtering
**What it does**: When loading a vocabulary file, the application now automatically filters out words that are NOT in the target language.

**Benefits**:
- Remove English translations automatically
- Filter out pure numbers (123, 456.789, etc.)
- Keep only words/phrases in the target language
- Works with mixed content files

**Example**:
```
Input file (mixed content):
γεια σου
hello
καλημέρα
good morning
123
ευχαριστώ

After loading (Greek selected):
γεια σου
καλημέρα
ευχαριστώ
```

**How it works**:
- Uses Unicode character range detection
- Checks each line for target language characters
- Filters lines with <50% target language characters
- Removes numeric-only lines

---

### 2. 🛑 Stop Processing Button
**What it does**: New "Stop Processing" button allows you to halt AI processing at any time.

**Location**: Right next to the "Start Processing" button

**Use cases**:
- Stop long-running batch processing
- Cancel if you realize you selected the wrong model
- Halt if results aren't what you expected
- Stop to make adjustments mid-processing

**Behavior**:
- Enabled only when processing is active
- Stops worker thread gracefully
- Updates status indicator back to "Ready" (yellow)
- Preserves any results generated before stopping

---

### 3. 🔄 Multi-Row Regeneration
**What it does**: Regenerate button now supports processing multiple selected rows simultaneously.

**Changes**:
- Button renamed: "Regenerate Selected Row" → "Regenerate Selected Rows"
- Table now supports multi-row selection (Ctrl+Click, Shift+Click)
- Can regenerate 1 or many rows in one operation

**How to use**:
1. Click a row to select it
2. Hold Ctrl (Cmd on Mac) and click more rows for individual selection
3. OR hold Shift and click to select a range
4. Click "🔄 Regenerate Selected Rows"
5. All selected rows will be reprocessed with AI

**Benefits**:
- Fix multiple incorrect translations at once
- Batch regenerate specific problematic entries
- More efficient workflow for corrections

---

### 4. 📁 Smart CSV Export
**What it does**: CSV save function now has intelligent defaults for filename and location.

**New behavior**:

**Default Filename**: `[input_filename]_AI.csv`
- Example: `greek_vocab.txt` → `greek_vocab_AI.csv`

**Default Location**: `output/` subdirectory
- Automatically created next to input file
- Example: `/path/to/greek_vocab.txt` → `/path/to/output/greek_vocab_AI.csv`

**Benefits**:
- Organized file structure
- Predictable naming convention
- No accidental overwrites of input files
- Easy to find generated files

**You can still**:
- Choose a different location in the save dialog
- Change the filename
- Use any of the delimiter options

---

### 5. 📏 Wider Model Dropdown
**What it does**: AI Model selection dropdown is now wider to display full model names.

**Change**: 
- Previous width: ~20 characters
- New width: ~35 characters (300px)

**Benefits**:
- See complete model names without truncation
- Better readability for long model names like "llama3.2:13b-instruct-q8_0"
- No need to hover/expand to see full name

---

## Other Improvements

### Output Directory Tracking
- Application now tracks and creates an `output/` subdirectory
- Shown in status messages after loading a file
- Used as default location for CSV saves

### Enhanced Status Messages
- Shows filtering statistics after loading file
- Example: "Filtered out 8 lines (non-target language or numbers)"
- Displays output directory location

### Better Error Handling
- Warning dialog if no target language words found
- Shows filtering statistics to help diagnose issues
- Helpful suggestions for fixing language selection

---

## Usage Tips

### Smart Extraction Workflow
1. **No File Prep Needed**: Load files with translations, numbers, or mixed content
2. **Automatic Cleaning**: App extracts only target language per line
3. **One Entry Per Line**: Each line becomes one clean vocabulary entry
4. **Review Extractions**: Check the table to verify extracted words

### Example Input Formats That Work
```
γεια σου - hello           ✓ Works
hello - γεια σου           ✓ Works  
123 καλημέρα 456           ✓ Works
ευχαριστώ (thank you)      ✓ Works
good morning καλημέρα      ✓ Works
pure english               ✗ Filtered out
12345                      ✗ Filtered out
```

### Language Filtering Best Practices
1. **Select language BEFORE loading file** - ensures proper filtering
2. **Review filtered count** - check status message to see what was removed
3. **Mixed files are OK** - app handles English translations mixed with target language

### Multi-Row Regeneration Workflow
1. Process entire vocabulary list first
2. Review results
3. Select problematic rows (Ctrl+Click multiple rows)
4. Regenerate all at once
5. Much faster than regenerating one at a time!

### Stopping Processing
- Safe to stop at any time
- Already-processed rows are kept
- Can continue from where you left off by processing remaining rows
- Or select unprocessed rows and regenerate them

### File Organization
```
my_project/
├── greek_vocab.txt          (your input file)
└── output/
    └── greek_vocab_AI.csv   (generated by app)
```

---

## Technical Details

### Language Detection Character Ranges
- **Greek**: U+0370 to U+03FF, U+1F00 to U+1FFF
- **Russian**: U+0400 to U+04FF (Cyrillic)
- **Japanese**: U+3040 to U+309F (Hiragana), U+30A0 to U+30FF (Katakana), U+4E00 to U+9FFF (Kanji)
- **Arabic**: U+0600 to U+06FF
- **Latin-based languages**: U+00C0 to U+00FF plus ASCII letters

### Selection Modes
- **Single**: Click a row
- **Multiple non-contiguous**: Ctrl+Click (Cmd+Click on Mac)
- **Range**: Click first row, Shift+Click last row
- **All**: Ctrl+A (Cmd+A on Mac)

---

## Compatibility

All changes are backwards compatible:
- Existing workflow still works
- All previous features retained
- No breaking changes to file formats
- Optional features - you can ignore if not needed

---

## Files Updated

- `vocabulary_builder.py` - Main application with all new features
- `README.md` - Updated documentation
- `QUICKSTART.md` - Updated quick start guide
- `test_mixed_vocab.txt` - New test file demonstrating filtering

---

## Version

Current version: 2.0
Previous version: 1.0
