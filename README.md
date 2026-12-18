# Termivox

**Voice Recognition Bridge for Linux** — Speak naturally, control your system, type hands-free.

> **Status: beta.** Local dictation works, and other parts are still fragile. See [What works and what is fragile](#-what-works-and-what-is-fragile)
> before you rely on it.

---

## 🎯 Overview

Termivox is a Linux-based voice recognition system that transforms your speech into text and system commands. Using offline voice recognition (Vosk), it provides:

- **Hands-free dictation** - Speak and watch your words appear
- **Voice-controlled system commands** - Copy, paste, click, scroll by voice
- **Multi-language support** - English and French recognition
- **Toggle control** - Pause/resume recognition instantly like a guitar pedal
- **Local by default** - Without AI enhancement, your voice and text stay on your computer

### 🔒 Privacy

| | Your voice | The recognized text |
|---|---|---|
| AI enhancement off (default) | stays on your computer | stays on your computer |
| AI enhancement on | stays on your computer | is sent to Google Gemini or OpenAI, with your own API key |

AI enhancement is off until you turn it on in `termivox init` or with
`termivox --ai`. When it is on, everything you dictate goes to the provider you
chose, under that provider's terms.

---

## 🧪 What works and what is fragile

**Works:**
- Offline dictation in English and French, typed in the active window (X11)
- Pause and resume with the hotkey or the widget

**Fragile:**
- **AI refinement.** It needs an API key with available credit and adds a delay to
  each sentence. When a request fails, the raw text is typed and the reason appears
  only in the terminal. It can also rephrase more than you want.
- **Voice commands and spoken punctuation.** They act only when Vosk hears the exact
  words. "Scroll down" or "nouvelle ligne" are often heard as something else, and
  then typed as text.
- **Recognition accuracy.** The voice models are Vosk's small ones. Noise, accents
  and proper names cause errors, and one model covers one language at a time.
- **French** needs its own model, downloaded by `termivox init` or
  `termivox-download-model --lang fr`.
- **Stopping.** With the widget open, Ctrl+C can freeze during shutdown. Closing the
  terminal ends Termivox.
- **Foot pedal, MIDI and other hardware** are placeholders. They do nothing yet.
- **Automated tests** cover the configuration and the AI buffering. The
  microphone, typing, hotkey, widget and tray are only tested by hand.

---

## ✨ Features

### 🎤 Voice Recognition
- **Offline speech-to-text** powered by Vosk
- **Bilingual support**: English (`en`) and French (`fr`)
- **Punctuation by voice** - Say "comma", "period", "question mark"
- **Edit commands** - "new line", "tab", "new paragraph"
- **System commands** - "copy", "paste", "click", "scroll up/down"

### 🤖 AI Enhancement (optional, sends your text to a cloud provider)
Refine the recognized text with Google Gemini or OpenAI:

- **Multi-provider support** - Google Gemini or OpenAI GPT
- **Intelligent understanding** - Handles natural speech patterns, hesitations, mixed languages
- **Bilingual** - Asks the AI to follow French, English or a mix of both
- **Smart punctuation** - Voice commands applied intelligently
- **Context preservation** - Maintains your intent and style
- **Buffering modes** - Realtime, sentence, or paragraph-based refinement

**How it works:**
```
Your speech → Vosk transcription → AI refinement → Text output
```

The AI understands:
- Natural speaking rhythm (pauses, "euh", "um")
- Mixed French/English in same sentence
- Technical terms preservation (Termivox, toggle, etc.)
- Voice punctuation commands ("comma", "virgule", "period")

**Example transformations:**
```
🎤 "ok là j'suis dans le métro euh attends... oui bref fais un paragraphe pour dire que Termivox fonctionne parfaitement virgule et que je vais l'utiliser pour écrire mes notes"

✨ "Termivox fonctionne parfaitement, et je vais l'utiliser pour écrire mes notes."
```

### 🎛️ Toggle Control
Control voice recognition ON/OFF with multiple interfaces:

#### ⌨️ **Global Hotkey**
- Press `Ctrl+Alt+V` from anywhere to toggle
- Customizable key combination
- Works across all applications

#### 🖱️ **Desktop Widget**
- Minimal floating window (160×70px)
- One-click toggle button
- Visual status: "LISTENING" (green) / "MUTED" (gray)
- Draggable, always-on-top
- Never steals cursor focus

#### 🎛️ **System Tray Icon**
- Green/red status indicator
- Click to toggle
- Right-click menu

#### 🎮 **Hardware Support** (planned, not working yet)
- USB foot pedal support
- MIDI controller integration
- Custom button devices

---

## 📦 Installation

### Prerequisites

**System Requirements:**
- Linux (tested on Ubuntu 24.04)
- Python 3.8+
- Microphone input

**System Dependencies:**
```bash
sudo apt install python3-pyaudio xdotool sox portaudio19-dev -y
```

### Quick Install (Recommended)

**Using pipx (isolated installation):**
```bash
# Install pipx if needed
sudo apt install pipx
pipx ensurepath

# Install Termivox (includes AI support)
pipx install termivox

# Run first-time setup
termivox init
```

**Using pip (global/venv installation):**
```bash
# Install Termivox (includes AI support)
pip install termivox

# Run first-time setup
termivox init
```

### From Source (Development)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Gerico1007/termivox.git
   cd termivox
   ```

2. **Create virtual environment:**
   ```bash
   python3 -m venv termivox-env
   source termivox-env/bin/activate
   ```

3. **Install in development mode:**
   ```bash
   # Install with all dependencies (includes AI support)
   pip install -e .
   ```

4. **Run first-time setup:**
   ```bash
   termivox init
   ```

### First-Time Setup Wizard

The `termivox init` command provides an interactive setup wizard that:

1. ✅ Checks system dependencies
2. 🌍 Lets you choose language (English/French)
3. 📥 Downloads voice recognition model
4. 🤖 Optionally configures AI enhancement
   - Choose provider (Gemini/OpenAI)
   - Add API key
5. 📝 Creates configuration files

**Example:**
```bash
$ termivox init

============================================================
🎤 Termivox - First-Time Setup Wizard
============================================================

Welcome to Termivox!
This wizard will help you set up voice recognition on your system.

📦 Checking dependencies...
✓ All dependencies found

🌍 Choose voice recognition language:
  → 1. English (en)
    2. French (fr)

Choice [1-2] (default: 1): 1

📥 Downloading voice model (en)...
✓ Voice model ready

🤖 AI Enhancement Setup

AI enhancement refines your voice transcription:
  • Corrects grammar naturally
  • Handles bilingual input (French/English)
  • Removes filler words
  • Processes voice commands

Your dictated text will be sent to the provider you choose.
Your voice stays on this computer.

Enable AI enhancement? [y/N]: y

Choose AI provider:
  → 1. Google Gemini (recommended, free tier available)
    2. OpenAI GPT (requires paid account)
    3. Skip for now

Choice [1-3] (default: 1): 1

📝 GEMINI API Key
Get your API key at: https://makersuite.google.com/app/apikey

Enter your GEMINI API key: AIza...

✓ API key file: ~/.termivox/.env
✓ Created config file: ~/.termivox/settings.json

============================================================
✅ Setup Complete!
============================================================

Next steps:
  1. Run: termivox
  2. Press Ctrl+Alt+V to toggle voice recognition
  3. Speak naturally - your words will be typed!

🤖 AI Enhancement: GEMINI (enabled)

For help: termivox --help
```

---

## 🚀 Usage

### Quick Start

**After installation, simply run:**
```bash
termivox
```

### CLI Commands

**First-time setup:**
```bash
termivox init                    # Interactive setup wizard
```

**Normal operation:**
```bash
termivox                         # Run with default settings
termivox --lang fr               # Use French
termivox --no-toggle             # Disable toggle (always-on mode)
```

**AI configuration:**
```bash
termivox --ai                    # Configure AI enhancement
```

**Help and version:**
```bash
termivox --help                  # Show help
termivox --version               # Show version
```

**From a source checkout**, after `pip install -e .` in `termivox-env`:
```bash
./run.sh                         # Activates termivox-env and runs termivox
./run.sh --lang fr               # Arguments are passed on
```

The files in `src/` import the installed `termivox` package, so `python src/main.py`
is not a supported way to start it.

### Toggle Control

Once Termivox is running, control it using:

**Hotkey:**
- Press `Ctrl+Alt+V` → Pauses/resumes voice recognition
- Works from any window, keeps cursor position

**Widget:**
- Click the floating "LISTENING" or "MUTED" button
- Drag the title bar to reposition
- Right-click to close widget

**Indicator:**
- **Green** = Voice recognition ACTIVE (listening)
- **Gray/Red** = Voice recognition MUTED (paused)

### Voice Commands

**Dictation:**
```
"Hello world" → types: Hello world
```

**Punctuation:**
```
"Hello comma world period" → types: Hello, world.
```

**Available punctuation:**
- comma, period, question mark, exclamation mark
- colon, semicolon, dash, quote, apostrophe

**Editing:**
```
"new line"       → ↵
"new paragraph"  → ↵↵
"tab"            → ⇥
```

**System Commands:**
```
"copy"           → Ctrl+C
"paste"          → Ctrl+V
"select all"     → Ctrl+A
"click"          → Mouse click
"scroll up"      → Scroll wheel up
"scroll down"    → Scroll wheel down
```

### Language Selection

The language chosen in `termivox init` is used by default. To change it once:

```bash
termivox --lang en
termivox --lang fr
```

Each language needs its own voice model. Speaking French to the English model
produces unrelated English words. To add a model:

```bash
termivox-download-model --lang fr
```

---

## ⚙️ Configuration

Termivox keeps all your files in one directory, `~/.termivox`:

| File | Content |
|---|---|
| `~/.termivox/settings.json` | Configuration |
| `~/.termivox/.env` | API keys, readable by you only |
| `~/.termivox/models/` | Voice models |

`termivox init` creates them and `termivox` reads them, whatever directory you
start it from. To use another configuration once, run
`termivox --config path/to/settings.json`. Files created by version 0.1.3 in
`~/.config/termivox` are copied over the first time you start Termivox. A `.env`
kept in a source checkout is no longer read, so move it to `~/.termivox/.env`.

Edit `~/.termivox/settings.json` to customize behavior:

```json
{
  "interfaces": {
    "hotkey": {
      "enabled": true,
      "key": "ctrl+alt+v"        // Change hotkey here
    },
    "tray": {
      "enabled": false            // Enable system tray icon
    },
    "widget": {
      "enabled": true,            // Desktop widget
      "position": {"x": 100, "y": 100},
      "size": {"width": 160, "height": 70},
      "always_on_top": true
    }
  },
  "voice": {
    "language": "en",             // Default language
    "auto_space": true            // Auto-add spaces
  },
  "ai": {
    "enabled": false,             // true sends your dictated text to the provider
    "provider": "gemini",         // "gemini" or "openai"
    "model": null,                // null = use default model
    "buffer_mode": "sentence",    // "realtime", "sentence", "paragraph"
    "buffer_size": 50             // Max characters before forcing refinement
  }
}
```

### AI Configuration Options

**Providers:**
- `"gemini"` - Google Gemini (default: gemini-flash-lite-latest)
- `"openai"` - OpenAI GPT (default: gpt-4o-mini)

**Buffer Modes:**
- `"realtime"` - Refine every phrase immediately (slower, most accurate)
- `"sentence"` - Refine after one second of silence, or a spoken period (balanced)
- `"paragraph"` - Wait for "new paragraph" (fewer requests)

In every mode, text also goes to the AI once it reaches `buffer_size` characters.

**API keys**, in `~/.termivox/.env` or in your environment (which wins if both are set):
```bash
GEMINI_API_KEY=your_gemini_key_here
OPENAI_API_KEY=your_openai_key_here
```

**Custom Hotkey Examples:**
- `"ctrl+shift+v"`
- `"ctrl+alt+t"`
- `"super+v"`

---

## 📁 Project Structure

```
termivox/
├── src/
│   ├── main.py                    # Main entry point with toggle support
│   ├── paths.py                   # Where user files live (~/.termivox)
│   ├── test_voice_script.py       # Standalone testing utility
│   ├── voice/
│   │   ├── recognizer.py          # Vosk voice recognition engine
│   │   └── __init__.py
│   ├── ai/                        # AI enhancement layer (NEW!)
│   │   ├── ai_service.py          # Multi-provider AI abstraction
│   │   └── __init__.py
│   ├── bridge/
│   │   ├── xdotool_bridge.py      # System command executor
│   │   └── __init__.py
│   ├── ui/                        # Toggle control interfaces
│   │   ├── toggle_controller.py   # Central state management
│   │   ├── hotkey_interface.py    # Global hotkey listener
│   │   ├── tray_interface.py      # System tray icon
│   │   ├── widget_interface.py    # Desktop widget
│   │   ├── hardware_interface.py  # Hardware button stub
│   │   ├── config_loader.py       # Configuration system
│   │   └── __init__.py
│   └── utils/
│       └── __init__.py
├── config/
│   └── settings.json              # Shipped defaults, used until `termivox init` runs
├── voice_models/                  # Vosk language models
│   └── vosk-model-small-en-us-0.15/
├── tests/                         # Automated tests (pytest)
├── .env.example                   # API key template (NEW!)
├── requirements.txt               # Python dependencies
├── run.sh                         # Launch script
├── download_model.py              # Model downloader
└── README.md
```

---

## 🛠️ Dependencies

**Python Packages:**
- `Vosk` - Offline speech recognition
- `pyaudio` - Microphone input
- `numpy` - Audio processing
- `pynput` - Global hotkey support
- `pystray` - System tray icon
- `Pillow` - Icon generation
- `xdotool` - System command execution
- `google-generativeai` - Gemini AI (optional)
- `openai` - OpenAI GPT (optional)

**System Packages:**
- `python3-pyaudio` - PyAudio bindings
- `xdotool` - Keyboard/mouse automation
- `sox` - Audio utilities
- `portaudio19-dev` - Audio development headers

---

## 🎨 Toggle Widget Design

**Minimal Professional Aesthetic:**

```
┌─────────────────────┐
│ TERMIVOX         ● │  ← Dark title bar (draggable)
├─────────────────────┤
│                     │
│    LISTENING        │  ← Green button (active state)
│                     │
└─────────────────────┘
```

**Features:**
- **Compact**: 160×70 pixels
- **Unfocusable**: Never steals cursor
- **Draggable**: Reposition anywhere
- **Color-coded**: Green (ON) / Gray (OFF)
- **Always-on-top**: Stays visible

---

## 🧪 Testing

**Test voice recognition without typing:**
```bash
termivox-test --lang en
```

**Test with toggle control:**
```bash
termivox
# Then try:
# 1. Speak something
# 2. Press Ctrl+Alt+V
# 3. Speak again (should not type)
# 4. Press Ctrl+Alt+V
# 5. Speak (should type again)
```

**Test different languages:**
```bash
termivox-test --lang fr  # French
termivox-test --lang en  # English
```

**Automated tests** (no microphone, display or API key needed):
```bash
pip install -e '.[dev]'
pytest
```

---

## 🐛 Troubleshooting

**Hotkey doesn't work:**
- Check terminal for errors
- Try different hotkey in `~/.termivox/settings.json`
- Ensure pynput is installed: `pip list | grep pynput`

**No voice recognition:**
- Check microphone: `arecord -l`
- Test PyAudio: `python -c "import pyaudio; print('OK')"`
- Verify Vosk model downloaded in `~/.termivox/models/`

**Widget not visible:**
- Enable in config: `"widget": {"enabled": true}`
- Check if tkinter available: `python -c "import tkinter"`

**System tray icon missing:**
- Desktop environment may not support system tray
- Use widget or hotkey instead
- Try enabling: `"tray": {"enabled": true}`

---

## 🤝 Contributing

Contributions welcome! Areas for enhancement:

- Additional language models
- Custom wake word detection
- Audio feedback on toggle
- Hardware button integration
- Voice command macros
- GUI configuration tool

**To contribute:**
1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open Pull Request

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🙏 Acknowledgments

- **Vosk** - Offline speech recognition engine
- **pynput** - Cross-platform input control
- **pystray** - System tray integration
- **xdotool** - X11 automation

---

## 🔮 Roadmap

- [x] AI-powered transcription enhancement (Gemini, OpenAI)
- [x] Multilingual AI understanding (French/English)
- [ ] Voice command macros
- [ ] Custom wake word support
- [ ] GUI settings editor
- [ ] Hardware button integration (foot pedal, MIDI)
- [ ] Audio feedback options
- [ ] Additional language models (Spanish, German, etc.)
- [ ] Plugin system for custom commands
- [ ] Cloud sync for settings (optional)
- [ ] Real-time AI streaming (word-by-word refinement)

---

**♠️ Nyro** - Structural foundation, modular architecture
**🌿 Aureon** - Flow preservation, accessibility focus
**🎸 JamAI** - Musical encoding, harmonic design

*Built with recursive intention. Speak, toggle, flow.*
