"""A voice support agent that answers only from your documentation.

A caller asks a question out loud, in Hindi, English or another Indian language.
  1. Gnani Prisma v3.0 transcribes it.
  2. Gnani Evon v3.5 turns it into a short English search query, and your docs are
     searched (BM25, no extra services).
  3. If nothing relevant is found, the agent says it doesn't know and offers a human.
     Otherwise Evon answers from the matching sections only, in the caller's language,
     and names the source briefly.
  4. Gnani Timbre v3.0 speaks the answer.

    python support_agent.py samples/questions --dry-run
    python support_agent.py samples/questions
    python support_agent.py --ask "मेरा कार्ड खो गया है, क्या करूँ?"
    python support_agent.py --mic
"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}
DONT_KNOW = {"hi-IN": "माफ़ कीजिए, इसकी जानकारी मेरे पास नहीं है। क्या मैं आपको किसी सहायक से जोड़ दूँ?",
             "en-IN": "Sorry, I don't have information on that. Shall I connect you to a person?",
             "ta-IN": "மன்னிக்கவும், இதைப் பற்றிய தகவல் என்னிடம் இல்லை. உங்களை ஒருவருடன் இணைக்கட்டுமா?"}


class Docs:
    """Markdown files split at headings, searched with BM25."""

    def __init__(self, folder: Path):
        if not folder.is_dir():
            raise gnani.GnaniError(f"Error: docs folder not found: {folder}")
        self.chunks = []
        for f in sorted(folder.glob("**/*.md")):
            title, current, body = f.stem, f.stem, []
            for line in f.read_text(encoding="utf-8").splitlines() + ["## end"]:
                m = re.match(r"^(#{1,3})\s+(.+)", line)
                if m:
                    if m.group(1) == "#":
                        title = m.group(2).strip()
                    if "".join(body).strip():
                        self.chunks.append({"source": f"{f.name} > {current}", "title": title, "text": " ".join(body).strip()})
                    current, body = m.group(2).strip(), []
                else:
                    body.append(line.strip())
        if not self.chunks:
            raise gnani.GnaniError(f"Error: no Markdown (.md) sections found in {folder}.")
        self.tokens = [self._tok(c["source"] + " " + c["text"]) for c in self.chunks]
        self.avg = sum(len(t) for t in self.tokens) / len(self.tokens)
        df = Counter(w for t in self.tokens for w in set(t))
        n = len(self.tokens)
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}

    @staticmethod
    def _tok(text: str) -> list[str]:
        return [w for w in gnani.normalize(text).split() if len(w) > 1]

    def search(self, query: str, k: int = 3) -> list[tuple[float, dict]]:
        q = self._tok(query)
        scores = []
        for toks, chunk in zip(self.tokens, self.chunks):
            tf = Counter(toks)
            s = sum(self.idf.get(w, 0) * tf[w] * 2.2 / (tf[w] + 1.2 * (0.25 + 0.75 * len(toks) / self.avg)) for w in q)
            scores.append((round(s, 2), chunk))
        return sorted(scores, key=lambda x: -x[0])[:k]


def mock_llm(messages: list[dict]) -> str:
    """Dry run stand-in for Evon: rewrites queries with a word list and answers from the first source."""
    system, user = messages[0]["content"], messages[-1]["content"]
    if "search query" in system:
        words = {"रिफंड": "refund", "refund": "refund", "UPI": "UPI", "दिन": "day limit", "पैसे": "send money", "लोन": "loan",
                 "कार्ड": "card block lost", "KYC": "KYC"}
        return " ".join(v for k, v in words.items() if k in user) or user
    first = user.split("SOURCE 1:")[1].split("\n")[1] if "SOURCE 1:" in user else ""
    return json.dumps({"found": bool(first), "answer": "(preview) " + first[:160], "source": "SOURCE 1"}, ensure_ascii=False)


def answer(question: str, language: str, docs: Docs, llm: gnani.LLM, min_score: float) -> dict:
    query = llm.chat([
        {"role": "system", "content": "Rewrite the customer's question as a short English search query for a help centre. "
                                      "Reply with the search query only."},
        {"role": "user", "content": question}], max_tokens=40, temperature=0).strip()
    hits = [(s, c) for s, c in docs.search(query) if s >= min_score]
    if not hits:
        return {"found": False, "answer": DONT_KNOW.get(language, DONT_KNOW["en-IN"]), "query": query, "source": None}
    context = "\n\n".join(f"SOURCE {i}: {c['source']}\n{c['text']}" for i, (_, c) in enumerate(hits, 1))
    reply = llm.chat_json([
        {"role": "system", "content": (
            "You are a voice support agent and you are an AI. Answer ONLY from the sources given. "
            f"Reply in {LANG_NAMES.get(language, 'the caller')}'s language, in at most two short spoken sentences, "
            "with no lists or markdown. If the sources don't answer the question, set found to false. "
            'Return JSON: {"found": true or false, "answer": "...", "source": "SOURCE n"}')},
        {"role": "user", "content": f"Question: {question}\n\n{context}"}], max_tokens=300, temperature=0.2)
    found = bool(reply.get("found")) and bool(reply.get("answer"))
    if found:
        reply["answer"] = gnani.ensure_language(llm, reply["answer"], language)
    src = None
    m = re.search(r"\d+", str(reply.get("source", "")))
    if found and m and 1 <= int(m.group(0)) <= len(hits):
        src = hits[int(m.group(0)) - 1][1]
    return {"found": found, "answer": reply.get("answer") if found else DONT_KNOW.get(language, DONT_KNOW["en-IN"]),
            "query": query, "source": src["source"] if src else None, "source_title": src["title"] if src else None}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Voice support agent grounded in your docs: Prisma v3.0 -> Evon v3.5 -> Timbre v3.0.")
    p.add_argument("questions", nargs="?", help="a spoken question (WAV) or a folder of them")
    p.add_argument("--ask", help="type a question instead of speaking it")
    p.add_argument("--mic", action="store_true", help="ask one question through the microphone")
    p.add_argument("--docs", default=str(HERE / "samples" / "docs"), help="folder of Markdown help articles")
    p.add_argument("--language", default="hi-IN", choices=gnani.LANGUAGES, help="language to answer in (default hi-IN)")
    p.add_argument("--voice", default="Kalpana", choices=gnani.ALL_VOICES, help="Timbre voice (default Kalpana)")
    p.add_argument("--min-score", type=float, default=1.5, help="search score below which it says it doesn't know (default 1.5)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre; spend nothing")
    return p


def main() -> None:
    args = build_parser().parse_args()
    docs = Docs(Path(args.docs))
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_llm)
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "support"
    out_dir.mkdir(parents=True, exist_ok=True)
    play = gnani.player() if args.mic else None

    items: list[tuple[str, str]] = []                              # (name, question text)
    if args.ask:
        items.append(("typed", args.ask))
    elif args.mic:
        print("Ask your question, then pause.")
        audio = gnani.record_until_silence(16000)
        items.append(("mic", client.stt(gnani.wav_bytes(audio, 16000), language=f"{args.language},en-IN")["transcript"]))
    elif args.questions:
        src = Path(args.questions)
        files = sorted(src.glob("*.wav")) if src.is_dir() else [src]
        if not files or not files[0].is_file():
            raise gnani.GnaniError(f"Error: no spoken questions found at {src}.")
        for f in files:
            items.append((f.stem, client.stt(f, language=f"{args.language},en-IN").get("transcript", "")))
    else:
        raise gnani.GnaniError("Error: give a spoken question or a folder of them, --ask \"your question\", or --mic.")

    log = []
    for name, question in items:
        if not question.strip():
            print(f"  {name}: (no speech heard)")
            continue
        result = answer(question, args.language, docs, llm, args.min_score)
        spoken = result["answer"]
        if result.get("source_title"):
            spoken += f" ({result['source_title']})"
        audio = client.tts_pcm(spoken, args.voice, args.language, 1.0, 24000)
        gnani.write_wav(out_dir / f"answer_{name}.wav", audio, 24000)
        if play:
            play(audio, 24000)
        print(f"  Q: {question}")
        print(f"     search: {result['query']}")
        print(f"  A: {spoken}")
        print(f"     source: {result.get('source') or 'none (said it does not know)'}")
        log.append({"name": name, "question": question, **result})
    (out_dir / "answers.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Answered {sum(1 for r in log if r['found'])} of {len(log)} from the docs. Audio in {out_dir}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
