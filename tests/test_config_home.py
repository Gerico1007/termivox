"""
What `termivox init` writes is what `termivox` reads.

Each test runs in an empty home directory, with no microphone, display or
network.
"""

import importlib
import json
import sys
from pathlib import Path
from unittest import mock

import pytest

from termivox import init_wizard, paths
from termivox.ui.config_loader import ConfigLoader

# French, no model download
FRENCH = ("2", "n")


@pytest.fixture
def home(tmp_path, monkeypatch):
    """An empty home, entered from a project that has its own config."""
    home = tmp_path / "home"
    project = tmp_path / "project"
    home.mkdir()
    (project / "config").mkdir(parents=True)
    (project / "config" / "settings.json").write_text('{"voice": {"language": "en"}}')

    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(project)
    return home


def run_init(monkeypatch, *answers):
    monkeypatch.setattr(init_wizard, "check_dependencies", lambda: True)
    replies = iter(answers)
    monkeypatch.setattr("builtins.input", lambda *_: next(replies))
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
        monkeypatch.setattr(sys, "argv", ["termivox", *args])
        with pytest.raises(Microphone):
            main.main()
    return opened


def test_termivox_starts_with_what_init_saved(home, monkeypatch):
    run_init(monkeypatch, *FRENCH)

    assert start_termivox(monkeypatch)["lang"] == "fr"


def test_init_writes_only_in_the_termivox_home(home, monkeypatch):
    project_before = {p: p.read_text() for p in home.parent.glob("project/**/*") if p.is_file()}

    run_init(monkeypatch, *FRENCH)

    written = {str(p.relative_to(home)) for p in home.rglob("*") if p.is_file()}
    assert written == {".termivox/settings.json"}
    assert project_before == {p: p.read_text() for p in home.parent.glob("project/**/*") if p.is_file()}


def test_settings_from_0_1_3_are_found(home, monkeypatch):
    old = home / ".config" / "termivox" / "config"
    old.mkdir(parents=True)
    (old / "settings.json").write_text(
        '{"voice": {"language": "fr"}, "ai": {"enabled": true, "provider": "gemini"}}')

    assert start_termivox(monkeypatch)["lang"] == "fr"
    assert (old / "settings.json").exists()


def test_settings_from_0_1_3_never_replace_newer_ones(home, monkeypatch):
    old = home / ".config" / "termivox" / "config"
    old.mkdir(parents=True)
    (old / "settings.json").write_text('{"voice": {"language": "en"}}')
    paths.home_dir().mkdir()
    paths.settings_file().write_text('{"voice": {"language": "fr"}}')

    paths.prepare_home()

    assert ConfigLoader.load()["voice"]["language"] == "fr"


def test_config_option_wins_over_the_home(home, monkeypatch, tmp_path):
    run_init(monkeypatch, *FRENCH)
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
    run_init(monkeypatch, "1", "n")

    assert json.loads(shipped.read_text()) == ConfigLoader.DEFAULT_CONFIG
    assert json.loads(paths.settings_file().read_text()) == ConfigLoader.DEFAULT_CONFIG
