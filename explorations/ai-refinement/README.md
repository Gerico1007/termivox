# AI refinement: an explored idea, not maintained

Version 0.1.3 of Termivox could send the text recognized by Vosk to Google Gemini
or OpenAI and type the corrected version. It was set aside in December 2026.
Termivox now does local dictation only.

Nothing here is part of the installed package. It gets no fixes and no support.

## What is here

| File | Content |
|---|---|
| `ai_service.py` | The Gemini and OpenAI clients, and the prompt |
| `integration.patch` | What connected it to the recognizer, the settings, the wizard and the command line |
| `test_ai_buffer.py` | Tests of when dictated text was sent to the AI |

## What we learned

- **It changes what leaves the computer.** The voice stayed local, but every
  dictated sentence went to the provider.
- **Waiting for punctuation does not work.** Vosk writes none, so a short sentence
  stayed unsent until more was said. One second of silence is a better signal.
- **The microphone must be read during the request.** Otherwise speech can be lost
  while the AI answers. Local dictation kept this fix.
- **Model names expire.** `gemini-2.0-flash-exp`, the default, stopped being served.
  The code here uses an alias that Google keeps current.
- **Failures were easy to miss.** Without credit or network, the raw text was typed
  and the reason appeared only in the terminal.

The last version was tested with a simulated AI. Its answers from the current Gemini
model were never checked.

## Putting it back, for an experiment

The patch applies to the commit that added this directory. From the root of the
repository:

```bash
mkdir src/ai
cp explorations/ai-refinement/ai_service.py src/ai/
cp explorations/ai-refinement/test_ai_buffer.py tests/
git apply explorations/ai-refinement/integration.patch
pip install -e '.[dev]'
pytest
termivox --ai
```

You need your own API key, `GEMINI_API_KEY` or `OPENAI_API_KEY`.
