"""The wizard says a voice model is ready only when it is."""

import requests

from termivox import download_model, init_wizard


def test_a_failed_download_is_reported_as_failed(tmp_path, monkeypatch, capsys):
    def offline(*_, **__):
        raise requests.ConnectionError("offline")

    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(download_model.requests, "get", offline)

    assert init_wizard.download_voice_model("fr") is False

    output = capsys.readouterr().out
    assert "Voice model ready" not in output
    assert "termivox-download-model --lang fr" in output


def test_a_model_already_there_is_ready(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    (download_model.get_models_dir() / "vosk-model-small-fr-0.22").mkdir()

    assert init_wizard.download_voice_model("fr") is True
