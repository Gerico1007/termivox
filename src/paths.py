"""
Where Termivox keeps its files.

Everything a user owns lives in one directory, ~/.termivox:

    ~/.termivox/settings.json   configuration
    ~/.termivox/.env            API keys
    ~/.termivox/models/         Vosk voice models

The setup wizard, the config loader, the API key loading, `termivox --ai` and
the model downloader all ask this module. None of them builds a path itself,
so what `termivox init` writes is what `termivox` reads.
"""

import shutil
from pathlib import Path


def home_dir() -> Path:
    return Path.home() / ".termivox"


def settings_file() -> Path:
    return home_dir() / "settings.json"


def env_file() -> Path:
    return home_dir() / ".env"


def models_dir() -> Path:
    return home_dir() / "models"


def prepare_home() -> Path:
    """
    Create ~/.termivox if needed and bring in files written by version 0.1.3.

    The 0.1.3 wizard wrote to ~/.config/termivox, which nothing read. Those
    files are copied once, never over an existing file, and the originals are
    left in place.
    """
    home = home_dir()
    home.mkdir(parents=True, exist_ok=True)

    legacy = Path.home() / ".config" / "termivox"
    for old, new in (
        (legacy / "config" / "settings.json", settings_file()),
        (legacy / ".env", env_file()),
    ):
        if old.is_file() and not new.exists():
            new.touch(mode=0o600)
            shutil.copyfile(old, new)
            print(f"[Config] Copied {old} to {new}")

    return home
