# Testing: 47 · Audio support agent grounded in your documentation

## Automatic check (free)

From this folder, with the virtual environment on (README Step 4.2):

**Windows**

```bat
python tests/test_smoke.py
```

**Mac**

```bash
python3 tests/test_smoke.py
```

It copies the folder to a temporary place, runs these with `--dry-run`, and checks they finish:

- `python support_agent.py samples/questions`
- `python whatsapp.py`

You should see a `PASS` line for each. Nothing is sent to Gnani.

## Real check with your key

**Windows**

```bat
python tests/test_smoke.py --live
```

**Mac**

```bash
python3 tests/test_smoke.py --live
```

Same commands, for real, using the key saved in `.env`. It costs a few paise. Run it once before publishing a change.

## Check by hand

After a real run (README Step 5):

1. The two covered questions are answered from the right article; the loan question gets "I don't know".
2. Each answer is in the caller's language.
3. `whatsapp.py` replies to the Tamil voice note in Tamil, with a romanised copy in the reply file.
4. Anything spoken is in the language you chose, and anything shown in an Indian script to people who may not read it has a romanised line next to it.
5. The run ends with a `[live]` line and no `Error:` lines.

## Check this cookbook in one command

From this cookbook's folder:

- `python tests/test_smoke.py` runs the preview in a clean copy, free.
- `python tests/test_smoke.py --live` does a real run with your key from `.env` (costs a few paise).

## Status

Previews and the fake-API checks pass on Python 3.9 and 3.13 (2026-12-08). Real run on 21 December 2026 (Windows, Python 3.14) with the Timbre-voiced samples: both questions in the docs were answered from the right page, the loan question was declined, and the Tamil WhatsApp note got a Tamil reply.
