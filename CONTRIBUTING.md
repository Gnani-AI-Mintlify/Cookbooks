# Contributing

Thanks for helping improve the Timbre 3 cookbooks. Fixes, clearer explanations and new recipes are all welcome.

## Report a problem

Open an issue with the **Report a problem** form. Include the cookbook number, the command you ran, and the full error or `Retrying` lines. Never paste your API key or bot token.

Found a security problem? Don't open an issue. Follow [SECURITY.md](SECURITY.md).

## Fix or improve a cookbook

1. Set up as in the main [README](README.md#how-to-run-any-cookbook), with `pip install -r requirements.txt`.
2. Edit the script, never the "Full script" copy in its README. Then run:

   ```bash
   python3 tools/sync_tags.py
   ```

   This copies the script into the README and keeps the model ID, tags and API client the same everywhere.
3. Dry-run the cookbook (no network):

   ```bash
   python3 tools/dry_run.py 003-quiz-host/make_quiz_host.py --questions 003-quiz-host/questions.json
   ```

4. Run the checks for mistakes fixed earlier (a few seconds). If you fixed a mistake, add a test for it there:

   ```bash
   python3 tools/test_fixes.py
   ```

5. Run it once live, listen to the output, and update the README's sample output, character count and "Last tested" line if they changed.
6. Open a pull request. CI checks that everything is in sync, runs those checks and dry-runs every cookbook.

## Add a new cookbook

Everything goes through GitHub: an issue to agree on the idea, then a pull request with the cookbook. We don't take cookbooks by email or zip file.

### How to submit one

1. **Propose it first.** Open an issue with the **New cookbook idea** template. Say what people would build, who it's for, and which Timbre 3 features it shows. This saves you building something that overlaps an existing cookbook.
2. **Wait for a maintainer to reply.** They'll say yes, suggest changes, or point you to a cookbook that already covers it. Once it's agreed, they'll confirm the number your cookbook will use.
3. **Fork the repo and make a branch**, for example `cookbook/101-short-name`.
4. **Build the cookbook** following the checklist below.
5. **Open a pull request** to `main`. Link the issue (`Closes #123`) and fill in every box in the pull request template.
6. **Pass CI and review.** CI checks that the script and README are in sync and dry-runs every cookbook. A maintainer will listen to your `sample.mp3`, run it, and may ask for changes. Push fixes to the same branch.
7. **Merge.** Once approved, a maintainer merges it and adds it to the main README if you haven't already.

Built a project with Timbre 3 that isn't a cookbook (an app, a demo, a product)? Open a **New cookbook idea** issue anyway and link it. If it can be turned into a short, runnable recipe, we'll help you shape it into one.

### What a cookbook needs

- Use the next free number after the last folder, always with three digits (for example `101-short-name/`), with one runnable script, sample input, a `README.md` and a short `sample.mp3` (a text-only cookbook ships a sample result file instead).
- Follow the README layout the others use: What you need, Setup, How it works, numbered steps, Full script, Run it, tips, Next steps.
- Paste the API client block between the `timbre-client:start` and `timbre-client:end` markers (copy it from any script), then run `sync_tags.py`.
- Use only the tags and voices in [tools/tags.json](tools/tags.json).
- Add the cookbook to both tables in the main README and to the dry-run step in [.github/workflows/ci.yml](.github/workflows/ci.yml).

## Style

- Short sentences, plain words, and real numbers from a live run.
- Keep keys in `.env`; never commit it or print a key or token in logs.
- Bump the pinned versions in `requirements.txt` only after re-running every cookbook.
