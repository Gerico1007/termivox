"""
Termivox Initialization Wizard

Interactive setup for first-time users:
- Downloads voice models
- Creates the config file

♠️ Nyro: Setup flow orchestration
🎸 JamAI: Smooth onboarding experience
🌿 Aureon: Guiding new users to voice freedom
"""

import copy
import os
import sys
import json

from termivox import paths
from termivox.ui.config_loader import ConfigLoader


def show_banner():
    """Show welcome banner."""
    print("\n" + "=" * 60)
    print("🎤 Termivox - First-Time Setup Wizard")
    print("=" * 60)
    print()


def prompt_yes_no(question: str, default: bool = True) -> bool:
    """Prompt user for yes/no question."""
    default_str = "Y/n" if default else "y/N"
    while True:
        response = input(f"{question} [{default_str}]: ").strip().lower()
        if response == '':
            return default
        if response in ['y', 'yes']:
            return True
        if response in ['n', 'no']:
            return False
        print("Please enter 'y' or 'n'")


def prompt_choice(question: str, choices: list, default: int = 0) -> str:
    """Prompt user for choice from list."""
    print(f"\n{question}")
    for i, choice in enumerate(choices, 1):
        marker = "→" if i == default + 1 else " "
        print(f"  {marker} {i}. {choice}")

    while True:
        response = input(f"\nChoice [1-{len(choices)}] (default: {default + 1}): ").strip()
        if response == '':
            return choices[default]
        try:
            choice_idx = int(response) - 1
            if 0 <= choice_idx < len(choices):
                return choices[choice_idx]
        except ValueError:
            pass
        print(f"Please enter a number between 1 and {len(choices)}")


def check_dependencies():
    """Check if required system dependencies are installed."""
    print("\n📦 Checking dependencies...")

    issues = []

    # Check for xdotool
    if os.system('which xdotool > /dev/null 2>&1') != 0:
        issues.append("xdotool not found. Install: sudo apt install xdotool")

    # Check for pyaudio dependencies
    if os.system('pkg-config --exists portaudio-2.0 > /dev/null 2>&1') != 0:
        issues.append("PortAudio not found. Install: sudo apt install portaudio19-dev")

    if issues:
        print("\n⚠️  Missing dependencies:")
        for issue in issues:
            print(f"  - {issue}")
        print()
        if not prompt_yes_no("Continue anyway?", default=False):
            return False
    else:
        print("✓ All dependencies found")

    return True


def download_voice_model(lang: str = 'en'):
    """Download Vosk voice model."""
    print(f"\n📥 Downloading voice model ({lang})...")
    print("This may take a few minutes...")

    try:
        from termivox.download_model import download_model
        downloaded = download_model(lang)
    except Exception as e:
        print(f"✗ Failed to download model: {e}")
        downloaded = False

    if downloaded:
        print("✓ Voice model ready")
    else:
        print(f"You can download it later with: termivox-download-model --lang {lang}")
    return downloaded


def create_config_file(lang: str):
    """Create or update config file."""
    config_file = paths.settings_file()

    config = copy.deepcopy(ConfigLoader.DEFAULT_CONFIG)
    config["voice"]["language"] = lang

    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)

    print(f"✓ Created config file: {config_file}")


def run_init_wizard():
    """Run the complete initialization wizard."""
    show_banner()

    print("Welcome to Termivox!")
    print("This wizard will help you set up voice recognition on your system.")
    print()

    # Get Termivox home
    termivox_home = paths.prepare_home()
    print(f"📁 Termivox directory: {termivox_home}")

    # Check dependencies
    if not check_dependencies():
        return 1

    # Choose language
    lang = prompt_choice(
        "\n🌍 Choose voice recognition language:",
        ["English (en)", "French (fr)"],
        default=0
    )
    lang_code = 'en' if 'English' in lang else 'fr'

    # Download voice model
    if prompt_yes_no(f"\nDownload {lang} voice model?", default=True):
        download_voice_model(lang_code)

    print("\n📝 Creating the configuration file...")
    create_config_file(lang_code)

    # Final summary
    print("\n" + "=" * 60)
    print("✅ Setup Complete!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("  1. Run: termivox")
    print("  2. Press Ctrl+Alt+V to toggle voice recognition")
    print("  3. Speak naturally - your words will be typed!")
    print()

    print("For help: termivox --help")
    print("Documentation: https://github.com/Gerico1007/termivox")
    print()

    return 0


if __name__ == '__main__':
    sys.exit(run_init_wizard())
