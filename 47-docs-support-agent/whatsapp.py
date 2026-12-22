"""WhatsApp voice-note auto-responder, built on the same grounded support agent (support_agent.py).

A customer sends a voice note in Tamil, Hindi or any Indian language. This:
  1. takes the WhatsApp Cloud API webhook for that message and fetches the voice note (OGG Opus),
  2. transcribes it with Gnani Prisma v3.0, detecting the language,
  3. answers only from your help docs with Gnani Evon v3.5 (or says it doesn't know),
  4. replies with a text message AND a voice note spoken by Gnani Timbre v3.0, in the customer's language.

Without WhatsApp credentials it runs on the sample webhook and voice note in samples/whatsapp/
and writes the exact messages it would send. With credentials in .env it can send them (--send)
or run as your live webhook (--serve).

    python whatsapp.py --dry-run                 # free preview with the sample Tamil voice note
    python whatsapp.py                           # real run on the sample
    python whatsapp.py --serve --send            # live webhook on http://localhost:8795/webhook
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import gnani
from support_agent import Docs, answer

HERE = Path(__file__).resolve().parent
GRAPH = "https://graph.facebook.com/v21.0"
VOICE = {"en-IN": "Tarika"}
MAX_WEBHOOK_BYTES = 1_000_000


def signature_ok(secret: str, body: bytes, header: str | None) -> bool:
    """True if Meta signed this exact body with your app secret (the X-Hub-Signature-256 header)."""
    expected = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected.encode(), (header or "").encode())


def voice_notes(payload: dict):
    """Yield (message_id, from_number, media_id) for every voice note in a Cloud API webhook payload."""
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            for msg in (change.get("value") or {}).get("messages", []):
                if msg.get("type") == "audio" and msg.get("audio", {}).get("id"):
                    yield msg["id"], msg.get("from", ""), msg["audio"]["id"]


def fetch_media(media_id: str, args) -> Path:
    """Download from WhatsApp when WHATSAPP_TOKEN is set; otherwise use <media_id>.ogg from --media-dir."""
    if not re.fullmatch(r"[\w-]+", media_id):     # it becomes a file name and part of a web address
        raise gnani.GnaniError("Error: the webhook has a voice note ID that is not valid.")
    local = Path(args.media_dir) / f"{media_id}.ogg"
    token = os.environ.get("WHATSAPP_TOKEN")
    if local.is_file() or not token or args.dry_run:
        if not local.is_file():
            raise gnani.GnaniError(f"Error: voice note {media_id} not found in {args.media_dir}, and WHATSAPP_TOKEN is not set.")
        return local
    import requests
    h = {"Authorization": f"Bearer {token}"}
    meta = requests.get(f"{GRAPH}/{media_id}", headers=h, timeout=20).json()
    if "url" not in meta:
        raise gnani.GnaniError(f"Error: WhatsApp did not return the voice note ({meta.get('error', {}).get('message', 'no detail')}).")
    data = requests.get(meta["url"], headers=h, timeout=60).content
    path = Path(args.out) / "inbox" / f"{media_id}.ogg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def send(to: str, text: str, ogg: Path) -> list[str]:
    import requests
    token, phone_id = os.environ.get("WHATSAPP_TOKEN"), os.environ.get("WHATSAPP_PHONE_NUMBER_ID")
    if not token or not phone_id:
        return ["not sent: add WHATSAPP_TOKEN and WHATSAPP_PHONE_NUMBER_ID to .env"]
    h = {"Authorization": f"Bearer {token}"}
    up = requests.post(f"{GRAPH}/{phone_id}/media", headers=h, timeout=60,
                       data={"messaging_product": "whatsapp", "type": "audio/ogg"},
                       files={"file": (ogg.name, ogg.read_bytes(), "audio/ogg")}).json()
    results = []
    r = requests.post(f"{GRAPH}/{phone_id}/messages", headers=h, timeout=20,
                      json={"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": text}})
    results.append(f"text {r.status_code}")
    if up.get("id"):
        r = requests.post(f"{GRAPH}/{phone_id}/messages", headers=h, timeout=20,
                          json={"messaging_product": "whatsapp", "to": to, "type": "audio", "audio": {"id": up["id"]}})
        results.append(f"voice note {r.status_code}")
    else:
        results.append(f"voice note upload failed: {up.get('error', {}).get('message', 'no detail')}")
    return results


def handle(payload: dict, ctx: dict, args) -> list[dict]:
    client, llm, docs = ctx["client"], ctx["llm"], ctx["docs"]
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "whatsapp"
    out_dir.mkdir(parents=True, exist_ok=True)
    done = []
    for msg_id, sender, media_id in voice_notes(payload):
        note = fetch_media(media_id, args)
        heard = client.stt(note, language="indic-auto", fmt="transcribe")
        question = (heard.get("transcript") or "").strip()
        lang = heard.get("detected_language_code") or gnani.script_language(question)
        lang = lang if lang in gnani.LANGUAGES else "hi-IN"
        if not question:
            reply_text = {"ta-IN": "மன்னிக்கவும், உங்கள் குரல் செய்தி தெளிவாக கேட்கவில்லை. மீண்டும் அனுப்புங்கள்."}.get(
                lang, "माफ़ कीजिए, आपका वॉइस नोट साफ़ सुनाई नहीं दिया। कृपया फिर से भेजिए।")
            result = {"found": False, "source": None}
        else:
            result = answer(question, lang, docs, llm, args.min_score)
            reply_text = result["answer"]
        name = "reply_" + re.sub(r"[^\w=-]", "_", msg_id.split(".")[-1])
        ogg = out_dir / f"{name}.ogg"
        ogg.write_bytes(client.tts(reply_text, VOICE.get(lang, "Lakshmi"), lang, 1.0, "ogg", 24000))
        record = {"message_id": msg_id, "from": sender, "language": lang, "question": question,
                  "question_romanised": gnani.romanise(question), "reply_text": reply_text,
                  "reply_romanised": gnani.romanise(reply_text), "source": result.get("source"),
                  "answered_from_docs": result.get("found"), "voice_reply": ogg.name,
                  "send_payloads": [
                      {"messaging_product": "whatsapp", "to": sender, "type": "text", "text": {"body": reply_text}},
                      {"messaging_product": "whatsapp", "to": sender, "type": "audio", "audio": {"id": "(media id returned when the voice note is uploaded)"}}]}
        if args.send and not args.dry_run:
            record["sent"] = send(sender, reply_text, ogg)
        (out_dir / f"{name}.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  from {sender} ({lang}): {question}")
        print(f"     ({record['question_romanised']})")
        print(f"  reply: {reply_text}")
        print(f"     source: {result.get('source') or 'none (said it does not know)'}; voice note: {ogg}")
        if record.get("sent"):
            print(f"     sent: {', '.join(record['sent'])}")
        done.append(record)
    return done


def serve(ctx: dict, args) -> None:
    verify, secret = os.environ.get("WHATSAPP_VERIFY_TOKEN"), os.environ.get("WHATSAPP_APP_SECRET")
    if not verify or not secret:
        raise gnani.GnaniError("Error: --serve needs WHATSAPP_VERIFY_TOKEN (any long random text you choose) and "
                               "WHATSAPP_APP_SECRET (Meta's developer console: App settings > Basic) in .env, "
                               "so that only WhatsApp can use your webhook.")

    class Hook(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):                        # Meta's one-time webhook verification
            from urllib.parse import parse_qs, urlparse
            q = parse_qs(urlparse(self.path).query)
            ok = hmac.compare_digest(q.get("hub.verify_token", [""])[0].encode(), verify.encode())
            self.send_response(200 if ok else 403)
            self.end_headers()
            self.wfile.write((q.get("hub.challenge", [""])[0] if ok else "forbidden").encode())

        def do_POST(self):
            length = self.headers.get("Content-Length") or "0"
            size = int(length) if length.isdecimal() else MAX_WEBHOOK_BYTES + 1
            body = self.rfile.read(size) if size <= MAX_WEBHOOK_BYTES else b""
            if size > MAX_WEBHOOK_BYTES or not signature_ok(secret, body, self.headers.get("X-Hub-Signature-256")):
                self.send_response(403)          # not from WhatsApp: ignore it
                self.end_headers()
                return
            self.send_response(200)              # answer WhatsApp at once; work in the background
            self.end_headers()
            try:
                payload = json.loads(body or b"{}")
            except json.JSONDecodeError:
                return
            threading.Thread(target=lambda: _safe(handle, payload, ctx, args), daemon=True).start()

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Hook)   # the tunnel runs on this computer
    print(f"Webhook listening on http://localhost:{args.port}/webhook. Ctrl+C to stop.")
    print("WhatsApp needs a public HTTPS address: expose this port with a tunnel (for example ngrok or cloudflared).")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")


def _safe(fn, *a):
    try:
        fn(*a)
    except gnani.GnaniError as exc:
        print(f"  {exc}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Answer WhatsApp voice notes from your docs, with a text and voice reply.")
    p.add_argument("webhook", nargs="?", default=str(HERE / "samples" / "whatsapp" / "webhook.json"),
                   help="a saved webhook payload (default: the sample)")
    p.add_argument("--media-dir", default=str(HERE / "samples" / "whatsapp"), help="where <media id>.ogg files are when not downloading")
    p.add_argument("--docs", default=str(HERE / "samples" / "docs"), help="folder of Markdown help articles")
    p.add_argument("--min-score", type=float, default=1.5, help="search score below which it says it doesn't know (default 1.5)")
    p.add_argument("--serve", action="store_true", help="run as a live webhook server")
    p.add_argument("--port", type=int, default=8795, help="webhook port (default 8795)")
    p.add_argument("--send", action="store_true", help="send the replies through WhatsApp (needs WHATSAPP_* in .env)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre; spend nothing")
    return p


def main() -> None:
    args = build_parser().parse_args()
    gnani.load_env()
    import support_agent
    client = gnani.Gnani(dry_run=args.dry_run)
    ctx = {"client": client, "docs": Docs(Path(args.docs)),
           "llm": gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=support_agent.mock_llm)}
    if args.serve:
        serve(ctx, args)
    else:
        path = Path(args.webhook)
        if not path.is_file():
            raise gnani.GnaniError(f"Error: webhook file not found: {path}")
        records = handle(json.loads(path.read_text(encoding="utf-8")), ctx, args)
        if not records:
            raise gnani.GnaniError("Error: the webhook has no voice notes in it.")
        print(f"Replies saved in {Path(args.out) / ('dry-run' if args.dry_run else '') / 'whatsapp'}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
