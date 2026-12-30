"""Keep the shared blocks identical across every cookbook script.

Four blocks are synced: ALLOWED_TAGS (from tools/tags.json), the Timbre client
(from tools/client_block.py, with MODEL and VOICES set from tools/tags.json), load_key(),
which reads .env (from tools/key_block.py), and save_text(), which keeps files people edited
by hand (from tools/edits_block.py). The "Full script"
code block in each cookbook README is then refreshed from the script itself.

Edit those files, then run from the repo root:

    python tools/sync_tags.py          # rewrite the block in every script
    python tools/sync_tags.py --check  # exit 1 if any script is out of sync,
                                       # or uses a tag that is not in tags.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START = "# --- timbre-tags:start ---"
END = "# --- timbre-tags:end ---"
BLOCK_RE = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
CLIENT_START, CLIENT_END = "# --- timbre-client:start ---", "# --- timbre-client:end ---"
CLIENT_RE = re.compile(re.escape(CLIENT_START) + r".*?" + re.escape(CLIENT_END), re.S)
KEY_RE = re.compile(r"# --- gnani-key:start ---.*?# --- gnani-key:end ---", re.S)
EDITS_RE = re.compile(r"# --- keep-edits:start ---.*?# --- keep-edits:end ---", re.S)
TAG_IN_STRING_RE = re.compile(r"(?<!\?P)(?<!\\g)<([a-z][a-z _-]*)>")  # not the name of a regex group, (?P<name>...)


def build_block(groups: dict[str, list[str]]) -> str:
    lines = [START, "ALLOWED_TAGS = {"]
    for group, tags in groups.items():
        lines.append(f"    # {group}")
        lines.append("    " + ", ".join(f'"{t}"' for t in tags) + ",")
    lines.append("}")
    lines.append(END)
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    config = json.loads((ROOT / "tools" / "tags.json").read_text())
    groups = config["groups"]
    client = (ROOT / "tools" / "client_block.py").read_text().strip()
    client = re.sub(r'^MODEL = "[^"]*"', f'MODEL = "{config["model"]}"', client, flags=re.M)
    voices = ", ".join(f'"{v}"' for v in config["voices"])
    client = re.sub(r"^VOICES = \(.*?\)", lambda _: f"VOICES = ({voices})", client, flags=re.M)
    key_block = (ROOT / "tools" / "key_block.py").read_text(encoding="utf-8").strip()
    edits_block = (ROOT / "tools" / "edits_block.py").read_text(encoding="utf-8").strip()
    allowed = {t for tags in groups.values() for t in tags}
    block = build_block(groups)
    problems = 0

    # A cookbook can also be split into sub-folders (31-payment-soundbox/online/), one level deep.
    for path in sorted([*ROOT.glob("[0-9][0-9]*-*/*.py"), *ROOT.glob("[0-9][0-9]*-*/*/*.py")]):
        source = path.read_text(encoding="utf-8")
        updated = KEY_RE.sub(lambda _: key_block, source)
        updated = EDITS_RE.sub(lambda _: edits_block, updated)
        if START in source:  # text-only cookbooks (58, 59, ...) have no shared blocks, only a README copy to refresh
            updated = BLOCK_RE.sub(block, updated)
            updated = CLIENT_RE.sub(lambda _: client, updated)
        if args.check and updated != source:
            print(f"OUT OF SYNC  {path.relative_to(ROOT)}")
            problems += 1
        elif not args.check and updated != source:
            path.write_text(updated, encoding="utf-8")
            print(f"updated      {path.relative_to(ROOT)}")

        # The README's "Full script" block must match the script.
        readme = path.parent / "README.md"
        if readme.exists():
            text = readme.read_text(encoding="utf-8")
            # Up to the first line that starts with ```, so an empty block (closing fence right
            # after the opening line) is filled instead of swallowing the text after it.
            full = re.compile(r"(```python " + re.escape(path.name) + r"\n).*?^(```)", re.S | re.M)
            new_text = full.sub(lambda m: m.group(1) + updated.rstrip("\n") + "\n" + m.group(2), text)
            if args.check and new_text != text:
                print(f"OUT OF SYNC  {readme.relative_to(ROOT)} (full script)")
                problems += 1
            elif not args.check and new_text != text:
                readme.write_text(new_text, encoding="utf-8")
                print(f"updated      {readme.relative_to(ROOT)}")

    # Tags used in sample inputs and script templates must exist in the list.
    for path in sorted([*ROOT.glob("[0-9][0-9]*-*/*"), *ROOT.glob("[0-9][0-9]*-*/*/*")]):
        if not path.is_file() or path.suffix not in {".py", ".json", ".txt", ".srt", ".md"} or path.name == "README.md":
            continue  # READMEs are generated docs that show bad tags on purpose
        if path.suffix in {".py", ".md"} and (ROOT / path.relative_to(ROOT).parts[0] / "gnani.py").exists():
            continue  # cookbooks 46-57 bring their own client (gnani.py); their code holds HTML and <placeholders>, not tags
        text = path.read_text(encoding="utf-8")
        text = BLOCK_RE.sub("", text)
        for tag in sorted(set(TAG_IN_STRING_RE.findall(text))):
            if tag not in allowed and tag not in {"i", "b", "u"}:
                print(f"UNKNOWN TAG  <{tag}> in {path.relative_to(ROOT)}")
                problems += 1

    print("OK" if not problems else f"{problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
