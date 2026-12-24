"""Test quickstart.py for free, against a pretend Gnani service. No credits, no network.

    python dry_run.py quickstart.py

The pretend service always hears the sample question, always gives the sample answer (both saved
in sample_run.json from a real run) and sends back sample.mp3 as the voice. That is enough to check
that the add-ons are installed, the program runs and your computer plays the file it saves.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last line
printed says how many characters a real run would bill.
"""

from __future__ import annotations

import json
import os
import runpy
import socket
import sys
from pathlib import Path

import requests
from openai.resources.chat.completions import Completions
from openai.types.chat import ChatCompletion

HERE = Path(__file__).resolve().parent
SAVED = json.loads((HERE / "sample_run.json").read_text(encoding="utf-8"))
LOG: list[dict] = []


class FakeResponse:
    status_code = 200
    text = ""

    def __init__(self, content: bytes = b"", payload: dict | None = None):
        self.content, self.payload = content, payload

    def json(self) -> dict | None:
        return self.payload


def fake_post(url, json=None, data=None, files=None, **_):
    """The SDK sends speech to text and text to speech through requests.post."""
    if "/stt/" in url:
        LOG.append({"url": url, "form": dict(data or {}), "files": sorted(files or {})})
        return FakeResponse(payload={"success": True, "transcript": SAVED["question"]})
    LOG.append({"url": url, "body": json})
    return FakeResponse(content=(HERE / "sample.mp3").read_bytes())


def fake_chat(self, **request):
    """The SDK sends chat through the openai package."""
    LOG.append({"url": f"{self._client.base_url}chat/completions", "body": request})
    return ChatCompletion.model_validate({
        "id": "dry-run", "object": "chat.completion", "created": 0, "model": request["model"],
        "choices": [{"index": 0, "finish_reason": "stop",
                     "message": {"role": "assistant", "content": SAVED["answer"]}}]})


def blocked(*args, **kwargs):
    raise OSError("the free test tried to use the internet, which is switched off")


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Usage: python dry_run.py quickstart.py")
    os.environ["GNANI_API_KEY"] = "vach_dry_run_key"  # your real key is not used here
    requests.post, Completions.create = fake_post, fake_chat
    socket.socket.connect = socket.create_connection = socket.getaddrinfo = blocked
    script = Path(sys.argv[1])
    sys.argv = [str(script if script.exists() else HERE / script.name), *sys.argv[2:]]  # works from any folder
    runpy.run_path(sys.argv[0], run_name="__main__")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "dry_run_requests.json").write_text(json.dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8")
    chars = sum(len(r["body"]["text"]) for r in LOG if "/tts/" in r["url"])
    print(f"[dry run] {len(LOG)} pretend requests, {chars} billable characters. Nothing sent, nothing charged.")


if __name__ == "__main__":
    main()
