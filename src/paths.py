"""
Where Termivox keeps its files.

Everything a user owns lives in one directory, ~/.termivox:

    ~/.termivox/settings.json   configuration
    ~/.termivox/models/         Vosk voice models

The setup wizard, the config loader and the model downloader all ask this
module. None of them builds a path itself, so what `termivox init` writes is what `termivox` reads.
"""

import shutil
from pathlib import Path


def home_dir() -> Path:
    return Path.home() / ".termivox"


def settings_file() -> Path:
    return home_dir() / "settings.json"


def models_dir() -> Path:
    return home_dir() / "models"


def prepare_home() -> Path:
    """
    Create ~/.termivox if needed and bring in the settings of version 0.1.3.

    The 0.1.3 wizard wrote them to ~/.config/termivox, which nothing read. They
    are copied once, never over an existing file, and the original stays.
    """
    home = home_dir()
    home.mkdir(parents=True, exist_ok=True)

    old = Path.home() / ".config" / "termivox" / "config" / "settings.json"
    new = settings_file()
    if old.is_file() and not new.exists():
        shutil.copyfile(old, new)
        print(f"[Config] Copied {old} to {new}")

    return home
