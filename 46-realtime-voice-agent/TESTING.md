# Testing: 46 · Realtime voice agent with interruption handling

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

- `python voice_agent.py --caller samples/caller.wav`
- `python playground.py --self-test`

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

1. In `conversation.wav`, the agent stops within a moment of the caller starting to speak.
2. `latency.csv` has a time to first audio for every turn after the greeting, and `True` under `interrupted` for each reply the caller spoke over.
3. In the playground, Simulate an interruption shows the audio dropped and the time it took.
4. Anything spoken is in the language you chose, and anything shown in an Indian script to people who may not read it has a romanised line next to it.
5. The run ends with a `[live]` line and no `Error:` lines.

## Check this cookbook in one command

From this cookbook's folder:

- `python tests/test_smoke.py` runs the preview in a clean copy, free.
- `python tests/test_smoke.py --live` does a real run with your key from `.env` (costs a few paise).

## Status

Previews and the fake-API checks pass on Python 3.9 and 3.13 (2026-12-08). Real run on 21 December 2026 (Windows, Python 3.14): every caller line was understood, barge-in stopped the agent about 0.1 s after the caller started talking, and the median time to first audio was 0.61 s. In a browser, the playground's simulated interruption stopped the answer and replied, and a refused microphone shows a clear message. Talking over it with a real microphone is still to be tried.
