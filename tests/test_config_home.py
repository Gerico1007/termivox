"""
What `termivox init` writes is what `termivox` reads.

Each test runs in an empty home directory, with no microphone, display,
network or real API key.
"""

import importlib
import json
import os
import stat
import sys
from pathlib import Path
from unittest import mock

import pytest

from termivox import init_wizard, paths
from termivox.ui.config_loader import ConfigLoader

FAKE_KEY = "fake-key-for-tests"


@pytest.fixture
def home(tmp_path, monkeypatch):
    """An empty home, entered from a project that has its own config and .env."""
    home = tmp_path / "home"
    project = tmp_path / "project"
    home.mkdir()
    (project / "config").mkdir(parents=True)
    (project / "config" / "settings.json").write_text('{"voice": {"language": "en"}}')
    (project / ".env").write_text("GEMINI_API_KEY=from-another-project\n")

    monkeypatch.setenv("HOME", str(home))
    # setenv first, so that a key loaded by the code under test is undone too
    for name in ("GEMINI_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.setenv(name, "")
        monkeypatch.delenv(name)
    monkeypatch.chdir(project)
    return home


def answer(monkeypatch, *answers):
    replies = iter(answers)
    monkeypatch.setattr("builtins.input", lambda *_: next(replies))


def run_init(monkeypatch, *answers):
    monkeypatch.setattr(init_wizard, "check_dependencies", lambda: True)
    answer(monkeypatch, *answers)
    assert init_wizard.run_init_wizard() == 0


def start_termivox(monkeypatch, *args):
    """Run the real main() up to the microphone; return what it would open."""
    opened = {}

    class Microphone(Exception):
        pass

    def recognizer(**kwargs):
        opened.update(kwargs)
        raise Microphone

    stubs = ("vosk", "pyaudio", "termivox.ui.hotkey_interface",
             "termivox.ui.tray_interface", "termivox.ui.widget_interface")
    with mock.patch.dict(sys.modules, {name: mock.MagicMock() for name in stubs}):
        sys.modules.pop("termivox.main", None)
        main = importlib.import_module("termivox.main")
        monkeypatch.setattr(main, "Recognizer", recognizer)
        monkeypatch.setattr(main, "create_ai_service", lambda **_: mock.MagicMock(
            api_key=os.environ.get("GEMINI_API_KEY")))
        monkeypatch.setattr(sys, "argv", ["termivox", *args])
        with pytest.raises(Microphone):
            main.main()
    return opened


# French, no model download, AI on, Gemini, key
FRENCH_WITH_AI = ("2", "n", "y", "1", FAKE_KEY)


def test_termivox_starts_with_what_init_saved(home, monkeypatch):
    run_init(monkeypatch, *FRENCH_WITH_AI)

    opened = start_termivox(monkeypatch)

    assert opened["lang"] == "fr"
    assert opened["ai_service"].api_key == FAKE_KEY


def test_init_writes_only_in_the_termivox_home(home, monkeypatch):
    project_before = {p: p.read_text() for p in home.parent.glob("project/**/*") if p.is_file()}

    run_init(monkeypatch, *FRENCH_WITH_AI)

    written = {str(p.relative_to(home)) for p in home.rglob("*") if p.is_file()}
    assert written == {".termivox/settings.json", ".termivox/.env"}
    assert project_before == {p: p.read_text() for p in home.parent.glob("project/**/*") if p.is_file()}


def test_key_file_is_private(home, monkeypatch):
    run_init(monkeypatch, *FRENCH_WITH_AI)

    assert stat.S_IMODE(paths.env_file().stat().st_mode) == 0o600


def test_running_init_again_without_a_key_keeps_the_saved_one(home, monkeypatch):
    run_init(monkeypatch, *FRENCH_WITH_AI)
    run_init(monkeypatch, "2", "n", "n")

    assert f"GEMINI_API_KEY={FAKE_KEY}" in paths.env_file().read_text().splitlines()


def test_ai_option_works_without_init(home, monkeypatch):
    answer(monkeypatch, "y", "1", FAKE_KEY)
    assert init_wizard.configure_ai() == 0

    assert start_termivox(monkeypatch)["ai_service"].api_key == FAKE_KEY


def test_ai_option_replaces_the_key_and_keeps_the_language(home, monkeypatch):
    run_init(monkeypatch, *FRENCH_WITH_AI)
    answer(monkeypatch, "y", "1", "second-fake-key")
    init_wizard.configure_ai()

    opened = start_termivox(monkeypatch)

    assert opened["lang"] == "fr"
    assert opened["ai_service"].api_key == "second-fake-key"
    assert FAKE_KEY not in paths.env_file().read_text()


def test_files_from_0_1_3_are_found(home, monkeypatch):
    old = home / ".config" / "termivox"
    (old / "config").mkdir(parents=True)
    (old / "config" / "settings.json").write_text(
        '{"voice": {"language": "fr"}, "ai": {"enabled": true, "provider": "gemini"}}')
    (old / ".env").write_text(f"GEMINI_API_KEY={FAKE_KEY}\n")

    opened = start_termivox(monkeypatch)

    assert opened["lang"] == "fr"
    assert opened["ai_service"].api_key == FAKE_KEY
    assert (old / ".env").exists()


def test_files_from_0_1_3_never_replace_newer_ones(home, monkeypatch):
    old = home / ".config" / "termivox" / "config"
    old.mkdir(parents=True)
    (old / "settings.json").write_text('{"voice": {"language": "en"}}')
    paths.home_dir().mkdir()
    paths.settings_file().write_text('{"voice": {"language": "fr"}}')

    paths.prepare_home()

    assert ConfigLoader.load()["voice"]["language"] == "fr"


def test_config_option_wins_over_the_home(home, monkeypatch, tmp_path):
    run_init(monkeypatch, *FRENCH_WITH_AI)
    other = tmp_path / "other.json"
    other.write_text(json.dumps({"voice": {"language": "en"}}))

    assert start_termivox(monkeypatch, "--config", str(other))["lang"] == "en"


def test_models_are_looked_up_where_they_are_downloaded(home):
    with mock.patch.dict(sys.modules, {"vosk": mock.MagicMock(), "pyaudio": mock.MagicMock()}):
        from termivox.download_model import get_models_dir
        from termivox.voice.recognizer import Recognizer

        model = get_models_dir() / "vosk-model-small-fr-0.22"
        model.mkdir()

        assert Recognizer._find_model(None, "fr") == model


def test_every_source_of_defaults_agrees(home, monkeypatch):
    shipped = Path(__file__).parent.parent / "config" / "settings.json"
    run_init(monkeypatch, "1", "n", "n")

    assert json.loads(shipped.read_text()) == ConfigLoader.DEFAULT_CONFIG
    assert json.loads(paths.settings_file().read_text()) == ConfigLoader.DEFAULT_CONFIG


def test_no_ai_unless_the_user_asked_for_it(home, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", FAKE_KEY)

    assert start_termivox(monkeypatch)["ai_service"] is None
