"""
When dictated text reaches the AI, and that listening goes on meanwhile.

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
ONE_SECOND = [SILENCE] * 4


class EndOfAudio(Exception):
    pass


class Microphone:
    def __init__(self, blocks):
        self.blocks = list(blocks)
        self.position = 0
        self.finished = threading.Event()

    def read(self, *_, **__):
        if self.position == len(self.blocks):
            self.finished.set()
            raise EndOfAudio
        block = self.blocks[self.position]
        self.position += 1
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

    def PartialResult(self):
        return json.dumps({"partial": ""})


class AI:
    def refine_transcription(self, text):
        return f"<{text.strip()}>"


@pytest.fixture
def dictate(monkeypatch):
    """Return what would be typed for a list of audio blocks."""
    modules = {"vosk": mock.MagicMock(KaldiRecognizer=Vosk), "pyaudio": mock.MagicMock()}
    with mock.patch.dict(sys.modules, modules):
        sys.modules.pop("termivox.voice.recognizer", None)
        module = importlib.import_module("termivox.voice.recognizer")
        monkeypatch.setattr(module.Recognizer, "_find_model", lambda *_: "model")

        def run(blocks, ai=None, mode="sentence", lang="fr"):
            listener = module.Recognizer(lang=lang, ai_service=ai or AI(), ai_buffer_mode=mode)
            listener.stream = run.microphone = Microphone(
                [(lambda b=b: b(listener)) if callable(b) else b for b in blocks])
            typed = []
            with pytest.raises(EndOfAudio):
                for text in listener.listen(stop_on_keyboard_interrupt=False):
                    typed.append(text)
            return typed

        yield run
    sys.modules.pop("termivox.voice.recognizer", None)


def test_a_short_sentence_is_typed_after_a_second_of_silence(dictate):
    assert dictate(["bonjour", *ONE_SECOND]) == ["<bonjour> "]


def test_a_breath_does_not_split_a_sentence(dictate):
    assert dictate(["je marche", SILENCE, SILENCE, "ce soir", *ONE_SECOND]) == ["<je marche ce soir> "]


def test_a_new_line_comes_after_the_text_dictated_before_it(dictate):
    assert dictate(["bonjour", "nouvelle ligne"]) == ["<bonjour> ", "\n"]


def test_paragraph_mode_waits_for_the_new_paragraph(dictate):
    typed = dictate(["bonjour", *ONE_SECOND, "ce soir", "nouveau paragraphe"], mode="paragraph")
    assert typed == ["<bonjour ce soir> ", "\n\n"]


def test_pausing_types_what_was_said_before_the_pause(dictate):
    def pause(listener):
        listener.pause()
        return SILENCE

    assert dictate(["bonjour", pause, "ceci est ignoré"]) == ["<bonjour> "]


def test_the_microphone_is_read_while_the_ai_answers(dictate):
    class SlowAI(AI):
        heard_everything = None

        def refine_transcription(self, text):
            if self.heard_everything is None:
                self.heard_everything = dictate.microphone.finished.wait(timeout=5)
            return super().refine_transcription(text)

    ai = SlowAI()
    typed = dictate(["bonjour", *ONE_SECOND, "ce soir", *ONE_SECOND], ai=ai)

    assert ai.heard_everything
    assert typed == ["<bonjour> ", "<ce soir> "]
