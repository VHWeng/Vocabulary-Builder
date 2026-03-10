#!/usr/bin/env python3
"""
Vocabulary Builder with Qt GUI and Ollama AI Integration
Extracts vocabulary words from text files and enriches them with AI-generated definitions,
pronunciations, and grammar notes.
"""

import sys
import csv
import re
import json
from pathlib import Path
from typing import List, Dict, Optional
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QComboBox, QLabel, QLineEdit, QTableWidget,
    QTableWidgetItem, QFileDialog, QTextEdit, QHeaderView, QMessageBox,
    QDialog, QTextBrowser, QScrollArea, QCheckBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QColor, QIcon
import requests
import unicodedata


# Dialect mapping for each language
DIALECT_MAPPING = {
    'el': [  # Greek
        ('mod', 'Modern Greek (Default)'),
        ('koine', 'Koine Greek'),
        ('ancient', 'Ancient Greek'),
        ('erasmian', 'Erasmian (Biblical)'),
        ('cypriot', 'Cypriot Greek')
    ],
    'en': [  # English
        ('us', 'US English (Default)'),
        ('uk', 'British English'),
        ('australian', 'Australian English'),
        ('canadian', 'Canadian English')
    ],
    'es': [  # Spanish
        ('european', 'European Spanish (Default)'),
        ('mexican', 'Mexican Spanish'),
        ('argentine', 'Rioplatense Spanish (Argentina/Uruguay)'),
        ('colombian', 'Colombian Spanish'),
        ('chilean', 'Chilean Spanish'),
        ('caribbean', 'Caribbean Spanish'),
        ('us_latino', 'US Latino Spanish')
    ],
    'fr': [  # French
        ('european', 'European French (Default)'),
        ('canadian', 'Canadian French (Québec)'),
        ('african', 'African French'),
        ('swiss', 'Swiss French'),
        ('belgian', 'Belgian French')
    ],
    'de': [  # German
        ('standard', 'Standard German (Default)'),
        ('austrian', 'Austrian German'),
        ('swiss', 'Swiss German'),
        ('bavarian', 'Bavarian German')
    ],
    'it': [  # Italian
        ('standard', 'Standard Italian (Default)'),
        ('tuscan', 'Tuscan Italian'),
        ('roman', 'Roman Italian'),
        ('neapolitan', 'Neapolitan Italian')
    ],
    'pt': [  # Portuguese
        ('european', 'European Portuguese (Default)'),
        ('brazilian', 'Brazilian Portuguese'),
        ('african', 'African Portuguese'),
        ('mozambican', 'Mozambican Portuguese')
    ]
    # Other languages will use a generic default
}


class OllamaWorker(QThread):
    """Worker thread for processing vocabulary with Ollama AI"""

    progress = pyqtSignal(int, dict)  # row_index, result_data
    finished = pyqtSignal()
    error = pyqtSignal(str)
    status_update = pyqtSignal(str)

    def __init__(self, words: List[str], language: str, dialect: str, model: str, lexiconic: bool, ollama_url: str = "http://localhost:11434"):
        super().__init__()
        self.words = words
        self.language = language
        self.dialect = dialect
        self.model = model
        self.lexiconic = lexiconic
        self.ollama_url = ollama_url
        self.is_running = True
        
    def stop(self):
        """Stop the worker thread"""
        self.is_running = False

    def _get_dialect_display_name(self) -> str:
        """Convert dialect code to human-readable display name"""
        dialect_names = {
            'mod': 'Modern Greek',
            'koine': 'Koine Greek',
            'ancient': 'Ancient Greek',
            'erasmian': 'Erasmian (Biblical) Greek',
            'cypriot': 'Cypriot Greek',
            'us': 'US English',
            'uk': 'British English',
            'australian': 'Australian English',
            'canadian': 'Canadian English',
            'european': 'European Spanish',
            'mexican': 'Mexican Spanish',
            'argentine': 'Rioplatense Spanish',
            'colombian': 'Colombian Spanish',
            'chilean': 'Chilean Spanish',
            'caribbean': 'Caribbean Spanish',
            'us_latino': 'US Latino Spanish',
            'african': 'African French',
            'swiss': 'Swiss French',
            'belgian': 'Belgian French',
            'standard': 'Standard German',
            'austrian': 'Austrian German',
            'swiss': 'Swiss German',
            'bavarian': 'Bavarian German',
            'tuscan': 'Tuscan Italian',
            'roman': 'Roman Italian',
            'neapolitan': 'Neapolitan Italian',
            'brazilian': 'Brazilian Portuguese',
            'african': 'African Portuguese',
            'mozambican': 'Mozambican Portuguese'
        }
        return dialect_names.get(self.dialect, '')
        
    def query_ollama(self, prompt: str) -> Optional[str]:
        """Query Ollama API"""
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                self.error.emit(f"Ollama API error: {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            self.error.emit(f"Connection error: {str(e)}")
            return None
            
    def extract_json_from_response(self, text: str) -> Optional[dict]:
        """Extract JSON from AI response, handling various formats"""
        # Try to find JSON in markdown code blocks
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass
        
        # Try to parse the entire response as JSON
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
            
        # Try to find JSON object in the text
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', text)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass
                
        return None
        
    def process_word(self, word: str) -> Dict[str, str]:
        """Process a single word/phrase with Ollama"""
        language_names = {
            'el': 'Greek',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'ja': 'Japanese',
            'zh': 'Chinese',
            'ko': 'Korean',
            'ar': 'Arabic',
            'hi': 'Hindi'
        }

        # Get readable language and dialect names
        lang_name = language_names.get(self.language, self.language)
        dialect_text = self._get_dialect_display_name()

        # Build language string with dialect if available
        if dialect_text:
            language_desc = f"{lang_name} ({dialect_text})"
        else:
            language_desc = lang_name

        if self.lexiconic:
            prompt = f"""Given the {language_desc} word or phrase: "{word}"

Please provide the following information in JSON format:

{{
  "definition": "English definition or translation",
  "pronunciation_english": "English pronunciation guide (simplified phonetic spelling)",
  "pronunciation_ipa": "IPA pronunciation notation",
  "grammar": "Brief grammar note (part of speech, gender if applicable, etc.)",
  "mnemonic": "Memory aid or mnemonic to help remember the word and pronunciation",
  "common_form_with_article": "The word in its common form with the appropriate definite article (if applicable). For languages with cases (e.g., Greek), use the nominative case. For non-nouns or languages without definite articles, leave this field empty or set it to the original word."
}}

Important: For pronunciation and mnemonic, use conventions appropriate for {dialect_text if dialect_text else 'this language'}.

Respond ONLY with the JSON object, no additional text."""
        else:
            prompt = f"""Given the {language_desc} word or phrase: "{word}"

Please provide the following information in JSON format:

{{
  "definition": "English definition or translation",
  "pronunciation_english": "English pronunciation guide (simplified phonetic spelling)",
  "pronunciation_ipa": "IPA pronunciation notation",
  "grammar": "Brief grammar note (part of speech, gender if applicable, etc.)",
  "mnemonic": "Memory aid or mnemonic to help remember the word and pronunciation"
}}

Important: For pronunciation and mnemonic, use conventions appropriate for {dialect_text if dialect_text else 'this language'}.

Respond ONLY with the JSON object, no additional text."""

        self.status_update.emit(f"Processing: {word}")
        response = self.query_ollama(prompt)
        
        if not response:
            return {
                'definition': 'Error: No response',
                'pronunciation_english': '',
                'pronunciation_ipa': '',
                'grammar': '',
                'mnemonic': '',
                'common_form_with_article': ''
            }
            
        # Try to extract JSON from response
        data = self.extract_json_from_response(response)
        
        if data:
            return {
                'definition': data.get('definition', ''),
                'pronunciation_english': data.get('pronunciation_english', ''),
                'pronunciation_ipa': data.get('pronunciation_ipa', ''),
                'grammar': data.get('grammar', ''),
                'mnemonic': data.get('mnemonic', ''),
                'common_form_with_article': data.get('common_form_with_article', '')
            }
        else:
            # Fallback: parse the response as plain text
            lines = response.strip().split('\n')
            return {
                'definition': response[:200] if len(response) > 200 else response,
                'pronunciation_english': '',
                'pronunciation_ipa': '',
                'grammar': '',
                'mnemonic': '',
                'common_form_with_article': ''
            }
    
    def run(self):
        """Process all words"""
        for i, word in enumerate(self.words):
            if not self.is_running:
                break
                
            if not word.strip():
                continue
                
            result = self.process_word(word.strip())
            self.progress.emit(i, result)
            
        self.finished.emit()


class VocabularyBuilder(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.worker = None
        self.current_file = None
        self.output_directory = None
        self.init_ui()
        
    def is_target_language(self, text: str, language_code: str) -> bool:
        """Check if text contains characters from the target language"""
        text = text.strip()
        
        # Skip empty lines
        if not text:
            return False
            
        # Skip lines that are purely numbers
        if text.replace('.', '').replace(',', '').replace('-', '').isdigit():
            return False
            
        # Define character ranges for different languages
        language_ranges = {
            'el': [  # Greek
                (0x0370, 0x03FF),  # Greek and Coptic
                (0x1F00, 0x1FFF),  # Greek Extended
            ],
            'es': [  # Spanish (Latin with accents)
                (0x00C0, 0x00FF),  # Latin-1 Supplement
                (0x0100, 0x017F),  # Latin Extended-A
            ],
            'fr': [  # French (Latin with accents)
                (0x00C0, 0x00FF),  # Latin-1 Supplement
                (0x0100, 0x017F),  # Latin Extended-A
            ],
            'de': [  # German (Latin with umlauts)
                (0x00C0, 0x00FF),  # Latin-1 Supplement
            ],
            'it': [  # Italian (Latin)
                (0x00C0, 0x00FF),  # Latin-1 Supplement
            ],
            'pt': [  # Portuguese (Latin with accents)
                (0x00C0, 0x00FF),  # Latin-1 Supplement
                (0x0100, 0x017F),  # Latin Extended-A
            ],
            'ru': [  # Russian
                (0x0400, 0x04FF),  # Cyrillic
                (0x0500, 0x052F),  # Cyrillic Supplement
            ],
            'ja': [  # Japanese
                (0x3040, 0x309F),  # Hiragana
                (0x30A0, 0x30FF),  # Katakana
                (0x4E00, 0x9FFF),  # CJK Unified Ideographs
            ],
            'zh': [  # Chinese
                (0x4E00, 0x9FFF),  # CJK Unified Ideographs
                (0x3400, 0x4DBF),  # CJK Extension A
            ],
            'ko': [  # Korean
                (0xAC00, 0xD7AF),  # Hangul Syllables
                (0x1100, 0x11FF),  # Hangul Jamo
            ],
            'ar': [  # Arabic
                (0x0600, 0x06FF),  # Arabic
                (0x0750, 0x077F),  # Arabic Supplement
            ],
            'hi': [  # Hindi
                (0x0900, 0x097F),  # Devanagari
            ],
        }
        
        ranges = language_ranges.get(language_code, [])
        
        # For Latin-based languages, also check for ASCII letters
        latin_languages = ['es', 'fr', 'de', 'it', 'pt']
        
        # Count characters in target script
        target_chars = 0
        total_chars = 0
        
        for char in text:
            if char.isspace() or char in '.,;:!?-\'\"':
                continue
                
            total_chars += 1
            code_point = ord(char)
            
            # Check if character is in target language range
            found_in_range = False
            for start, end in ranges:
                if start <= code_point <= end:
                    target_chars += 1
                    found_in_range = True
                    break
            
            # For Latin languages, also accept ASCII letters
            if not found_in_range and language_code in latin_languages and char.isascii() and char.isalpha():
                target_chars += 1
                
        # If we have characters and at least 50% are target language, accept it
        if total_chars > 0 and target_chars / total_chars >= 0.5:
            return True
            
        # Skip if it's mostly English (for non-Latin languages)
        if language_code not in latin_languages:
            english_chars = sum(1 for c in text if c.isascii() and c.isalpha())
            if english_chars > total_chars * 0.5:
                return False
                
        return target_chars > 0
        
    def extract_target_language_words(self, text: str, language_code: str) -> Optional[str]:
        """Extract only target language words/phrases from a line, removing English and numbers"""
        text = text.strip()
        
        if not text:
            return None
            
        # Define character ranges for different languages
        language_ranges = {
            'el': [  # Greek
                (0x0370, 0x03FF),  # Greek and Coptic
                (0x1F00, 0x1FFF),  # Greek Extended
            ],
            'es': [  # Spanish (Latin with accents)
                (0x00C0, 0x00FF),  # Latin-1 Supplement
                (0x0100, 0x017F),  # Latin Extended-A
            ],
            'fr': [  # French (Latin with accents)
                (0x00C0, 0x00FF),  # Latin-1 Supplement
                (0x0100, 0x017F),  # Latin Extended-A
            ],
            'de': [  # German (Latin with umlauts)
                (0x00C0, 0x00FF),  # Latin-1 Supplement
            ],
            'it': [  # Italian (Latin)
                (0x00C0, 0x00FF),  # Latin-1 Supplement
            ],
            'pt': [  # Portuguese (Latin with accents)
                (0x00C0, 0x00FF),  # Latin-1 Supplement
                (0x0100, 0x017F),  # Latin Extended-A
            ],
            'ru': [  # Russian
                (0x0400, 0x04FF),  # Cyrillic
                (0x0500, 0x052F),  # Cyrillic Supplement
            ],
            'ja': [  # Japanese
                (0x3040, 0x309F),  # Hiragana
                (0x30A0, 0x30FF),  # Katakana
                (0x4E00, 0x9FFF),  # CJK Unified Ideographs
            ],
            'zh': [  # Chinese
                (0x4E00, 0x9FFF),  # CJK Unified Ideographs
                (0x3400, 0x4DBF),  # CJK Extension A
            ],
            'ko': [  # Korean
                (0xAC00, 0xD7AF),  # Hangul Syllables
                (0x1100, 0x11FF),  # Hangul Jamo
            ],
            'ar': [  # Arabic
                (0x0600, 0x06FF),  # Arabic
                (0x0750, 0x077F),  # Arabic Supplement
            ],
            'hi': [  # Hindi
                (0x0900, 0x097F),  # Devanagari
            ],
        }
        
        ranges = language_ranges.get(language_code, [])
        latin_languages = ['es', 'fr', 'de', 'it', 'pt']
        
        # Build a new string with only target language characters
        result_chars = []
        
        for char in text:
            code_point = ord(char)
            
            # Always keep punctuation and spaces that are part of phrases
            if char in ' .,;:!?-\'\"':
                result_chars.append(char)
                continue
            
            # Check if character is in target language range
            in_range = False
            for start, end in ranges:
                if start <= code_point <= end:
                    result_chars.append(char)
                    in_range = True
                    break
            
            # For Latin languages, conditionally accept ASCII letters
            if not in_range and language_code in latin_languages and char.isascii() and char.isalpha():
                result_chars.append(char)
        
        # Clean up the result
        result = ''.join(result_chars).strip()
        
        # Remove multiple spaces
        result = re.sub(r'\s+', ' ', result)
        
        # Remove trailing punctuation
        result = result.strip('.,;:!?-\'\" ')
        
        # Return None if result is empty or only punctuation
        if not result or all(c in ' .,;:!?-\'\"' for c in result):
            return None
            
        return result
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("Vocabulary Builder with Ollama AI")
        self.setGeometry(100, 100, 1200, 800)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Top section: File input and language selection
        top_layout = QHBoxLayout()

        self.file_label = QLabel("Input File:")
        top_layout.addWidget(self.file_label)

        self.file_input = QLineEdit()
        self.file_input.setPlaceholderText("Select a text file...")
        top_layout.addWidget(self.file_input)

        self.browse_button = QPushButton("Load File")
        self.browse_button.clicked.connect(self.load_file)
        top_layout.addWidget(self.browse_button)

        self.language_label = QLabel("Language:")
        top_layout.addWidget(self.language_label)

        self.language_combo = QComboBox()
        self.language_combo.addItems([
            "Greek (el)",
            "Spanish (es)",
            "French (fr)",
            "German (de)",
            "Italian (it)",
            "Portuguese (pt)",
            "Russian (ru)",
            "Japanese (ja)",
            "Chinese (zh)",
            "Korean (ko)",
            "Arabic (ar)",
            "Hindi (hi)"
        ])
        self.language_combo.setCurrentIndex(0)  # Default to Greek
        self.language_combo.currentIndexChanged.connect(self.update_dialect_options)
        top_layout.addWidget(self.language_combo)

        self.dialect_label = QLabel("Dialect:")
        top_layout.addWidget(self.dialect_label)

        self.dialect_combo = QComboBox()
        self.dialect_combo.setMinimumWidth(200)  # Width for dialect names
        top_layout.addWidget(self.dialect_combo)

        self.lexiconic_checkbox = QCheckBox("Lexiconic")
        self.lexiconic_checkbox.setToolTip("Convert lexicon entries to common form with definite article")
        top_layout.addWidget(self.lexiconic_checkbox)

        # Initialize dialect options for default language
        self.update_dialect_options()

        # Add stretch to push help button to the right edge
        top_layout.addStretch()

        # Add help button at top right corner
        self.help_button = QPushButton("?")
        self.help_button.setFixedSize(30, 30)
        self.help_button.setToolTip("Show Help")
        self.help_button.clicked.connect(self.show_help)
        self.help_button.setStyleSheet("""
            QPushButton {
                font-weight: bold;
                font-size: 16px;
                border: 1px solid #888;
                border-radius: 15px;
                background-color: #f0f0f0;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
                border: 1px solid #555;
            }
        """)
        top_layout.addWidget(self.help_button)

        main_layout.addLayout(top_layout)
        
        # AI Model section
        ai_layout = QHBoxLayout()
        
        self.model_label = QLabel("AI Model:")
        ai_layout.addWidget(self.model_label)
        
        self.model_combo = QComboBox()
        self.model_combo.setEditable(True)
        self.model_combo.setMinimumWidth(300)  # Width for ~35 characters
        self.model_combo.addItems(["llama3.2", "llama3.1", "mistral", "phi3"])
        ai_layout.addWidget(self.model_combo)
        
        self.update_models_button = QPushButton("Update Ollama Model List")
        self.update_models_button.clicked.connect(self.update_model_list)
        ai_layout.addWidget(self.update_models_button)
        
        self.process_button = QPushButton("Start Processing")
        self.process_button.clicked.connect(self.start_processing)
        self.process_button.setEnabled(False)
        ai_layout.addWidget(self.process_button)
        
        self.stop_button = QPushButton("Stop Processing")
        self.stop_button.clicked.connect(self.stop_processing)
        self.stop_button.setEnabled(False)
        ai_layout.addWidget(self.stop_button)
        
        self.status_indicator = QLabel("●")
        self.status_indicator.setStyleSheet("color: yellow; font-size: 20px;")
        self.status_indicator.setToolTip("Ready")
        ai_layout.addWidget(self.status_indicator)

        ai_layout.addStretch()
        main_layout.addLayout(ai_layout)
        
        # Table widget for vocabulary
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Reference Text (Word/Phrase)",
            "Definition/Translation",
            "Pronunciation (English)",
            "IPA Pronunciation",
            "Image Description",
            "Image Filename",
            "Basic Grammar",
            "Mnemonics (Modern Greek)"
        ])
        
        # Enable multi-row selection
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        
        # Make columns resizable
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setStretchLastSection(True)
        
        # Set minimum column widths
        self.table.setColumnWidth(0, 200)
        self.table.setColumnWidth(1, 250)
        self.table.setColumnWidth(2, 150)
        self.table.setColumnWidth(3, 150)
        self.table.setColumnWidth(4, 150)
        self.table.setColumnWidth(5, 150)
        self.table.setColumnWidth(6, 200)
        self.table.setColumnWidth(7, 200)
        
        main_layout.addWidget(self.table)
        
        # Regenerate button
        regen_layout = QHBoxLayout()
        self.regen_button = QPushButton("🔄 Regenerate Selected Rows")
        self.regen_button.clicked.connect(self.regenerate_selected)
        self.regen_button.setEnabled(False)
        regen_layout.addWidget(self.regen_button)
        regen_layout.addStretch()
        main_layout.addLayout(regen_layout)
        
        # Bottom section: Save and export
        bottom_layout = QHBoxLayout()
        
        self.save_button = QPushButton("Save CSV File")
        self.save_button.clicked.connect(self.save_csv)
        self.save_button.setEnabled(False)
        bottom_layout.addWidget(self.save_button)
        
        self.delimiter_label = QLabel("Delimiter:")
        bottom_layout.addWidget(self.delimiter_label)
        
        self.delimiter_combo = QComboBox()
        self.delimiter_combo.addItems([
            'Pipe "|" (default)',
            'Comma ","',
            'Semicolon ";"',
            'Colon ":"'
        ])
        self.delimiter_combo.setCurrentIndex(0)
        bottom_layout.addWidget(self.delimiter_combo)
        
        self.exit_button = QPushButton("Exit")
        self.exit_button.clicked.connect(self.close)
        bottom_layout.addWidget(self.exit_button)
        
        bottom_layout.addStretch()
        main_layout.addLayout(bottom_layout)
        
        # Status text box
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setMaximumHeight(100)
        self.status_text.setPlaceholderText("Status messages will appear here...")
        main_layout.addWidget(self.status_text)
        
        self.log_status("Application started. Ready to load vocabulary file.")

    def show_help(self):
        """Show help dialog with help.md content"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Help - Vocabulary Builder")
        dialog.setModal(True)
        dialog.resize(800, 600)

        layout = QVBoxLayout(dialog)

        # Create text browser for help content
        text_browser = QTextBrowser()
        text_browser.setOpenExternalLinks(True)

        # Load help.md content
        try:
            help_path = Path(__file__).parent / "help.md"
            with open(help_path, 'r', encoding='utf-8') as f:
                content = f.read()
            text_browser.setMarkdown(content)
        except Exception as e:
            text_browser.setPlainText(f"Error loading help file: {e}")

        layout.addWidget(text_browser)

        # Add close button
        close_button = QPushButton("Close")
        close_button.clicked.connect(dialog.accept)
        layout.addWidget(close_button)

        dialog.exec()
        
    def log_status(self, message: str):
        """Add a status message to the status text box"""
        self.status_text.append(message)
        
    def get_delimiter(self) -> str:
        """Get the selected delimiter"""
        delimiter_map = {
            'Pipe "|" (default)': '|',
            'Comma ","': ',',
            'Semicolon ";"': ';',
            'Colon ":"': ':'
        }
        return delimiter_map[self.delimiter_combo.currentText()]
        
    def get_language_code(self) -> str:
        """Get the selected language code"""
        text = self.language_combo.currentText()
        # Extract code from "Language (code)" format
        match = re.search(r'\(([a-z]{2})\)', text)
        return match.group(1) if match else 'el'

    def get_dialect(self) -> str:
        """Get the selected dialect code"""
        text = self.dialect_combo.currentText()
        # Extract code from "Dialect Name (code)" format if present
        match = re.search(r'\(([a-z_]+)\)', text)
        return match.group(1) if match else 'default'

    def update_dialect_options(self):
        """Update dialect dropdown based on selected language"""
        language_code = self.get_language_code()

        # Clear current dialect options
        self.dialect_combo.clear()

        # Get dialect options for selected language
        if language_code in DIALECT_MAPPING:
            dialect_options = DIALECT_MAPPING[language_code]
            for code, name in dialect_options:
                self.dialect_combo.addItem(f"{name} ({code})")
            # Set first item as default
            self.dialect_combo.setCurrentIndex(0)
            self.dialect_combo.setEnabled(True)
        else:
            # For languages without specific dialects, show generic option
            self.dialect_combo.addItem("Standard (default)")
            self.dialect_combo.setEnabled(False)

    def load_file(self):
        """Load vocabulary file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Vocabulary File",
            "",
            "Text Files (*.txt);;All Files (*)"
        )
        
        if file_path:
            try:
                # Set output directory to "output" subdirectory relative to input file
                input_path = Path(file_path)
                self.output_directory = input_path.parent / "output"
                self.output_directory.mkdir(exist_ok=True)
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # Get selected language
                language_code = self.get_language_code()
                
                # Extract words/phrases (one per line, skip empty lines)
                all_lines = [line.strip() for line in content.split('\n') if line.strip()]
                
                # Extract only target language words from each line
                words = []
                for line in all_lines:
                    extracted = self.extract_target_language_words(line, language_code)
                    if extracted:
                        words.append(extracted)
                
                if not words:
                    self.log_status(f"Error: No words in target language found in {file_path}")
                    QMessageBox.warning(
                        self,
                        "No Target Language Words",
                        f"No words in the selected language ({language_code}) were found in the file.\n"
                        f"Total lines: {len(all_lines)}, Words extracted: {len(words)}\n\n"
                        "Try:\n"
                        "- Checking if the correct language is selected\n"
                        "- Verifying the file contains words in the target language"
                    )
                    return
                    
                filtered_count = len(all_lines) - len(words)
                    
                self.current_file = file_path
                self.file_input.setText(file_path)
                
                # Populate table with words
                self.table.setRowCount(len(words))
                for i, word in enumerate(words):
                    self.table.setItem(i, 0, QTableWidgetItem(word))
                    for j in range(1, 8):
                        self.table.setItem(i, j, QTableWidgetItem(""))
                        
                self.log_status(f"Loaded {len(words)} words from {Path(file_path).name}")
                if filtered_count > 0:
                    self.log_status(f"Filtered out {filtered_count} lines (non-target language or numbers)")
                self.log_status(f"Output directory: {self.output_directory}")
                    
                self.process_button.setEnabled(True)
                self.save_button.setEnabled(True)
                self.regen_button.setEnabled(True)
                
            except Exception as e:
                self.log_status(f"Error loading file: {str(e)}")
                QMessageBox.critical(self, "Error", f"Failed to load file:\n{str(e)}")
                
    def update_model_list(self):
        """Update the list of available Ollama models"""
        try:
            self.log_status("Fetching Ollama models...")
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                models = [model['name'] for model in data.get('models', [])]
                
                if models:
                    current_text = self.model_combo.currentText()
                    self.model_combo.clear()
                    self.model_combo.addItems(models)
                    
                    # Try to restore previous selection
                    index = self.model_combo.findText(current_text)
                    if index >= 0:
                        self.model_combo.setCurrentIndex(index)
                        
                    self.log_status(f"Found {len(models)} Ollama models")
                else:
                    self.log_status("No Ollama models found. Please install models first.")
            else:
                self.log_status(f"Error: Ollama API returned status {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            self.log_status(f"Error connecting to Ollama: {str(e)}")
            QMessageBox.warning(
                self,
                "Connection Error",
                "Could not connect to Ollama.\nMake sure Ollama is running on localhost:11434"
            )
            
    def set_status_indicator(self, status: str):
        """Set the status indicator color"""
        colors = {
            'ready': ('yellow', 'Ready'),
            'busy': ('red', 'Processing...'),
            'done': ('green', 'Completed')
        }
        color, tooltip = colors.get(status, ('yellow', 'Ready'))
        self.status_indicator.setStyleSheet(f"color: {color}; font-size: 20px;")
        self.status_indicator.setToolTip(tooltip)
        
    def start_processing(self):
        """Start processing vocabulary with Ollama"""
        if self.table.rowCount() == 0:
            self.log_status("Error: No words to process")
            return
            
        # Get all words from column 0
        words = []
        for i in range(self.table.rowCount()):
            item = self.table.item(i, 0)
            if item and item.text().strip():
                words.append(item.text())
                
        if not words:
            self.log_status("Error: No valid words found")
            return
            
        model = self.model_combo.currentText()
        if not model:
            self.log_status("Error: No AI model selected")
            return
            
        language = self.get_language_code()
        dialect = self.get_dialect()
        lexiconic_enabled = self.lexiconic_checkbox.isChecked()

        self.log_status(f"Starting processing of {len(words)} words with model '{model}'...")
        self.log_status(f"Language: {self.language_combo.currentText()}, Dialect: {self.dialect_combo.currentText()}")
        self.set_status_indicator('busy')
        self.process_button.setEnabled(False)
        self.stop_button.setEnabled(True)

        # Create and start worker thread
        self.worker = OllamaWorker(words, language, dialect, model, lexiconic_enabled)
        self.worker.progress.connect(self.on_progress)
        self.worker.finished.connect(self.on_finished)
        self.worker.error.connect(self.on_error)
        self.worker.status_update.connect(self.log_status)
        self.worker.start()
        
    def stop_processing(self):
        """Stop the current processing"""
        if self.worker and self.worker.isRunning():
            self.log_status("Stopping processing...")
            self.worker.stop()
            self.worker.wait()
            self.log_status("Processing stopped by user")
            self.set_status_indicator('ready')
            self.process_button.setEnabled(True)
            self.stop_button.setEnabled(False)
        
    def on_progress(self, row: int, data: Dict[str, str]):
        """Handle progress update from worker"""
        # If lexiconic feature is enabled, replace column 0 with common_form_with_article
        if self.lexiconic_checkbox.isChecked():
            common_form = data.get('common_form_with_article', '').strip()
            if common_form:
                self.table.setItem(row, 0, QTableWidgetItem(common_form))

        self.table.setItem(row, 1, QTableWidgetItem(data.get('definition', '')))
        self.table.setItem(row, 2, QTableWidgetItem(data.get('pronunciation_english', '')))
        self.table.setItem(row, 3, QTableWidgetItem(data.get('pronunciation_ipa', '')))
        self.table.setItem(row, 6, QTableWidgetItem(data.get('grammar', '')))
        self.table.setItem(row, 7, QTableWidgetItem(data.get('mnemonic', '')))

        # Scroll to current row
        self.table.scrollToItem(self.table.item(row, 0))
        
    def on_finished(self):
        """Handle worker completion"""
        self.log_status("Processing completed!")
        self.set_status_indicator('done')
        self.process_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.worker = None
        
    def on_error(self, message: str):
        """Handle worker error"""
        self.log_status(f"Error: {message}")
        
    def regenerate_selected(self):
        """Regenerate the selected rows"""
        selected_rows = sorted(set(index.row() for index in self.table.selectedIndexes()))
        
        if not selected_rows:
            self.log_status("Please select one or more rows to regenerate")
            return
            
        # Get words from selected rows
        words_to_process = []
        for row in selected_rows:
            word_item = self.table.item(row, 0)
            if word_item and word_item.text().strip():
                words_to_process.append((row, word_item.text().strip()))
            else:
                self.log_status(f"Warning: Row {row + 1} has no word, skipping")
        
        if not words_to_process:
            self.log_status("Error: No valid words in selected rows")
            return
            
        model = self.model_combo.currentText()
        language = self.get_language_code()
        dialect = self.get_dialect()
        lexiconic_enabled = self.lexiconic_checkbox.isChecked()

        if len(words_to_process) == 1:
            self.log_status(f"Regenerating row {words_to_process[0][0] + 1}: {words_to_process[0][1]}")
        else:
            self.log_status(f"Regenerating {len(words_to_process)} selected rows...")

        self.log_status(f"Language: {self.language_combo.currentText()}, Dialect: {self.dialect_combo.currentText()}")

        self.set_status_indicator('busy')
        self.process_button.setEnabled(False)
        self.stop_button.setEnabled(True)

        # Create worker for selected words
        words_only = [word for _, word in words_to_process]
        self.worker = OllamaWorker(words_only, language, dialect, model, lexiconic_enabled)
        
        # Create a mapping from worker index to table row
        self.regenerate_row_mapping = {i: row for i, (row, _) in enumerate(words_to_process)}
        
        # Connect progress with row mapping
        self.worker.progress.connect(self.on_regenerate_progress)
        self.worker.finished.connect(self.on_finished)
        self.worker.error.connect(self.on_error)
        self.worker.status_update.connect(self.log_status)
        self.worker.start()
        
    def on_regenerate_progress(self, worker_index: int, data: Dict[str, str]):
        """Handle progress update for regeneration with row mapping"""
        actual_row = self.regenerate_row_mapping.get(worker_index, worker_index)
        self.on_progress(actual_row, data)
        
    def save_csv(self):
        """Save the table data to CSV"""
        if self.table.rowCount() == 0:
            self.log_status("Error: No data to save")
            return
            
        # Generate default filename
        if self.current_file:
            input_path = Path(self.current_file)
            default_name = f"{input_path.stem}_AI.csv"
            
            # Use output subdirectory if available
            if self.output_directory:
                default_path = self.output_directory / default_name
            else:
                default_path = input_path.parent / default_name
        else:
            default_path = Path("vocabulary_AI.csv")
            
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save CSV File",
            str(default_path),
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            try:
                delimiter = self.get_delimiter()
                
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f, delimiter=delimiter)
                    
                    # Write header
                    headers = []
                    for col in range(self.table.columnCount()):
                        headers.append(self.table.horizontalHeaderItem(col).text())
                    writer.writerow(headers)
                    
                    # Write data
                    for row in range(self.table.rowCount()):
                        row_data = []
                        for col in range(self.table.columnCount()):
                            item = self.table.item(row, col)
                            row_data.append(item.text() if item else "")
                        writer.writerow(row_data)
                        
                self.log_status(f"Saved {self.table.rowCount()} rows to {Path(file_path).name}")
                QMessageBox.information(self, "Success", f"CSV file saved successfully!\n{file_path}")
                
            except Exception as e:
                self.log_status(f"Error saving CSV: {str(e)}")
                QMessageBox.critical(self, "Error", f"Failed to save CSV:\n{str(e)}")
                
    def closeEvent(self, event):
        """Handle application close"""
        if self.worker and self.worker.isRunning():
            reply = QMessageBox.question(
                self,
                "Confirm Exit",
                "Processing is still running. Are you sure you want to exit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.worker.stop()
                self.worker.wait()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    window = VocabularyBuilder()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
