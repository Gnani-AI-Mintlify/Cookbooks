"""Hands-free proof-of-delivery logger: a driver's spoken update becomes a structured dispatch event.

"Order 4821 Koramangala gate pe deliver ho gaya, customer ne cash ₹850 diya."
  1. Gnani Prisma v3.0 transcribes the update, with area names and payment words as keyterms.
  2. Gnani Evon v3.5 extracts order ID, delivery status, payment mode, amount and any reason.
  3. Rules you can read in this file check it against the day's manifest and route exceptions:
     unknown order, cash amount that doesn't match, cash taken on a prepaid order, failed or
     rescheduled delivery, or an update too unclear to trust.
  4. Gnani Timbre v3.0 reads a short confirmation back to the driver, so they never look at the phone.

Output: one event per update in dispatch_events.jsonl, exceptions.csv for the ops desk, and
an optional POST of each event to your dispatch webhook.

    python app.py --dry-run                   # free preview with the three updates in public/
    python app.py                             # real run
    python app.py my-update.m4a --driver DRV-07
    python app.py --mic --driver DRV-07       # speak an update now
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
SAMPLE_RATE = 16000
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".ogg", ".aac", ".flac"}
STATUSES = {"delivered", "failed", "partially_delivered", "returned", "rescheduled"}
MODES = {"cash", "upi", "card", "prepaid", "none"}
ROUTES = {  # exception -> team that handles it
    "unknown_order": "ops", "amount_mismatch": "finance", "cash_on_prepaid": "finance",
    "not_delivered": "customer_support", "unclear_update": "driver_callback", "missing_payment": "finance",
}


def route(event: dict, manifest: dict) -> list[dict]:
    """Deterministic checks. Each exception says what's wrong and who should act."""
    issues = []
    order = manifest.get(str(event.get("order_id") or ""))
    if not event.get("order_id") or event.get("confidence", 1) < 0.6:
        issues.append({"type": "unclear_update", "detail": "order ID missing or update unclear; call the driver"})
    elif order is None:
        issues.append({"type": "unknown_order", "detail": f"order {event['order_id']} is not on today's manifest"})
    if order and event.get("status") == "delivered":
        expected = float(order.get("cod_amount") or 0)
        mode = event.get("payment_mode")
        amount = event.get("amount")
        if order.get("payment", "").lower() == "cod":
            if amount is None or mode in ("none", "prepaid", None):
                issues.append({"type": "missing_payment", "detail": f"COD order delivered but no payment heard (expected Rs {expected:.0f})"})
            elif abs(float(amount) - expected) > 0.5:
                issues.append({"type": "amount_mismatch", "detail": f"collected Rs {float(amount):.0f}, expected Rs {expected:.0f}"})
        elif order.get("payment", "").lower() == "prepaid" and mode == "cash":
            issues.append({"type": "cash_on_prepaid", "detail": "cash collected on a prepaid order"})
    if event.get("status") in ("failed", "rescheduled", "returned"):
        issues.append({"type": "not_delivered", "detail": event.get("reason") or event["status"]})
    for i in issues:
        i["route_to"] = ROUTES[i["type"]]
    return issues


def mock_extract(messages: list[dict]) -> str:
    text = messages[-1]["content"]
    m = re.search(r"\b(\d{4})\b", text)
    amount = re.search(r"₹\s*(\d+)", text)
    status = "failed" if "नहीं है" in text else "delivered"
    mode = "upi" if "UPI" in text else ("cash" if "cash" in text else "none")
    return json.dumps({"order_id": m.group(1) if m else None, "status": status, "payment_mode": mode if status == "delivered" else "none",
                       "amount": int(amount.group(1)) if amount and status == "delivered" else None,
                       "location_note": "(preview)", "reason": "customer not available, will retry tomorrow" if status == "failed" else None,
                       "confidence": 0.9})


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Driver voice update to dispatch event with Gnani Prisma v3.0 and Evon v3.5.")
    p.add_argument("updates", nargs="?", default=str(HERE / "public"), help="an update recording, or a folder of them (default public/)")
    p.add_argument("--mic", action="store_true", help="speak one update into the microphone")
    p.add_argument("--manifest", default=str(HERE / "data" / "manifest.csv"), help="today's orders CSV")
    p.add_argument("--driver", default="DRV-01", help="driver ID to stamp on events (default DRV-01)")
    p.add_argument("--webhook", default=os.environ.get("DISPATCH_WEBHOOK_URL"), help="POST each event here (or set DISPATCH_WEBHOOK_URL)")
    p.add_argument("--no-confirm", action="store_true", help="don't make the spoken confirmation for the driver")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre; spend nothing")
    return p


def main() -> None:
    gnani.load_env()  # first, because --webhook takes its default from DISPATCH_WEBHOOK_URL in .env
    args = build_parser().parse_args()
    mpath = Path(args.manifest)
    if not mpath.is_file():
        raise gnani.GnaniError(f"Error: manifest not found: {mpath}")
    manifest = {r["order_id"]: r for r in csv.DictReader(open(mpath, encoding="utf-8-sig"))}
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_extract)
    keyterms = sorted({r["area"] for r in manifest.values()}) + ["COD", "UPI", "cash", "deliver", "order"]

    if args.mic:
        print("Speak the update, then pause.")
        items = [("mic", gnani.wav_bytes(gnani.record_until_silence(SAMPLE_RATE), SAMPLE_RATE), None)]
    else:
        src = Path(args.updates)
        files = sorted(f for f in src.iterdir() if f.suffix.lower() in AUDIO_EXT) if src.is_dir() else [src]
        if not files or not files[0].is_file():
            raise gnani.GnaniError(f"Error: no update recordings found at {src}.")
        items = [(f.stem, f, None) for f in files]

    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "dispatch"
    out_dir.mkdir(parents=True, exist_ok=True)
    events_f = open(out_dir / "dispatch_events.jsonl", "a", encoding="utf-8")
    exceptions = []
    for name, audio, _ in items:
        heard = client.stt(audio, language="hi-IN,en-IN", fmt="codemix", keyterms=keyterms).get("transcript", "").strip()
        print(f"\n{name}: {heard or '(nothing heard)'}")
        data = llm.chat_json([
            {"role": "system", "content": (
                "Extract a delivery status update spoken by a driver in Hindi, English or a mix. Return JSON: order_id "
                "(digits only, null if not said), status (delivered|failed|partially_delivered|returned|rescheduled), "
                "payment_mode (cash|upi|card|prepaid|none), amount (number in rupees or null), location_note, reason "
                "(why not delivered, in English, or null), confidence (0 to 1, how sure you are the update is complete).")},
            {"role": "user", "content": heard or "(silence)"}], max_tokens=300, temperature=0)
        status = data.get("status") if data.get("status") in STATUSES else "failed"
        mode = data.get("payment_mode") if data.get("payment_mode") in MODES else "none"
        try:
            amount = float(data["amount"]) if data.get("amount") is not None else None
        except (TypeError, ValueError):
            amount = None
        event = {"event_id": f"{args.driver}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}",
                 "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "driver": args.driver,
                 "order_id": re.sub(r"\D", "", str(data.get("order_id") or "")) or None, "status": status,
                 "payment_mode": mode, "amount": amount, "location_note": data.get("location_note"),
                 "reason": data.get("reason"), "confidence": float(data.get("confidence") or 0), "transcript": heard}
        event["exceptions"] = route(event, manifest)
        events_f.write(json.dumps(event, ensure_ascii=False) + "\n")
        amount_text = f", Rs {amount:.0f} {mode}" if amount is not None else ""
        print(f"  -> order {event['order_id']}: {status}{amount_text}")
        for e in event["exceptions"]:
            print(f"  !! {e['type']} -> {e['route_to']}: {e['detail']}")
            exceptions.append({"order_id": event["order_id"], "driver": args.driver, **e, "transcript": heard})
        if args.webhook and not args.dry_run:
            import requests
            try:
                r = requests.post(args.webhook, json=event, timeout=10)
                print(f"  posted to webhook: {r.status_code}")
            except requests.RequestException as exc:
                print(f"  could not post to webhook ({exc.__class__.__name__}); the event is still saved")
        if not args.no_confirm:
            if event["exceptions"]:
                say = f"ऑर्डर {event['order_id'] or ''} नोट कर लिया। ऑफिस से आपको कॉल आएगा।"
            else:
                say = f"ऑर्डर {event['order_id']} {'डिलीवर' if status == 'delivered' else status}" + \
                      (f", {amount:.0f} रुपये {mode}" if amount is not None else "") + "। धन्यवाद।"
            gnani.write_wav(out_dir / f"confirm_{name}.wav", client.tts_pcm(say, "Avinash", "hi-IN", 1.2, 24000), 24000)
            print(f"  driver hears: {say}")
    events_f.close()
    if exceptions:
        path = out_dir / "exceptions.csv"  # added to on every run, like dispatch_events.jsonl
        new = not path.exists()
        with open(path, "a", newline="", encoding="utf-8-sig" if new else "utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["order_id", "driver", "type", "route_to", "detail", "transcript"])
            if new:
                w.writeheader()
            w.writerows(exceptions)
    print(f"\nDone: {len(items)} update(s), {len(exceptions)} exception(s). Files in {out_dir}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
