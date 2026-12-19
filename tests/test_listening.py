"""
What is typed for what is heard, and when the microphone is read.

Vosk and the microphone are replaced: each audio block is either silence or
the text Vosk would recognize at that moment.
"""

import importlib
import json
import sys
import threading
from unittest import mock

import pytest

SILENCE = ""


class EndOfAudio(Exception):
    pass


class Microphone:
    def __init__(self, blocks):
        self.blocks = list(blocks)
        self.finished = threading.Event()

    def read(self, *_, **__):
        if not self.blocks:
            self.finished.set()
            raise EndOfAudio
        block = self.blocks.pop(0)
        return block() if callable(block) else block

    def start_stream(self):
        pass

    stop_stream = close = start_stream


class Vosk:
    def __init__(self, *_):
        self.text = ""

    def AcceptWaveform(self, block):
        self.text = block
        return block != SILENCE

    def Result(self):
        return json.dumps({"text": self.text})


@pytest.fixture
def listener(monkeypatch):
    """A French listener whose microphone the test fills."""
    modules = {"vosk": mock.MagicMock(KaldiRecognizer=Vosk), "pyaudio": mock.MagicMock()}
    with mock.patch.dict(sys.modules, modules):
        sys.modules.pop("termivox.voice.recognizer", None)
        module = importlib.import_module("termivox.voice.recognizer")
        monkeypatch.setattr(module.Recognizer, "_find_model", lambda *_: "model")
        yield module.Recognizer(lang="fr")
    sys.modules.pop("termivox.voice.recognizer", None)


def dictate(listener, blocks, while_typing=lambda: None):
    listener.stream = Microphone(blocks)
    typed = []
    with pytest.raises(EndOfAudio):
        for text in listener.listen(stop_on_keyboard_interrupt=False):
            typed.append(text)
            while_typing()
    return typed


def test_each_phrase_is_typed_with_its_punctuation(listener):
    blocks = ["bonjour virgule ça va", SILENCE, "nouvelle ligne", "à ce soir"]

    assert dictate(listener, blocks) == ["bonjour , ça va ", "\n", "à ce soir "]


def test_what_is_said_during_a_pause_is_not_typed(listener):
    def pause():
        listener.pause()
        return SILENCE

    def resume():
        listener.resume()
        return SILENCE

    blocks = ["bonjour", pause, "ceci est ignoré", resume, "à ce soir"]

    assert dictate(listener, blocks) == ["bonjour ", "à ce soir "]


def test_the_microphone_is_read_while_text_is_being_typed(listener):
    heard_everything = []

    def slow_typing():
        heard_everything.append(listener.stream.finished.wait(timeout=5))

    typed = dictate(listener, ["bonjour", SILENCE, "à ce soir"], while_typing=slow_typing)

    assert typed == ["bonjour ", "à ce soir "]
    assert all(heard_everything)
