"""The "after" app: the same help assistant, now using Evon.

    python3 app_after.py "Refund kitne din mein aayega?"
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

load_dotenv()
RULES = Path(__file__).with_name("system_prompt.txt").read_text(encoding="utf-8")

client = OpenAI(
    base_url="https://api.vachana.ai/v1",
    api_key=os.getenv("GNANI_API_KEY") or sys.exit("Error: Set GNANI_API_KEY in your .env file."),
)


def answer(question: str) -> str:
    reply = client.chat.completions.create(
        model="evon-v3.5",
        reasoning_effort="none",
        messages=[{"role": "system", "content": RULES}, {"role": "user", "content": question}],
        temperature=0.2,
        max_completion_tokens=300,
    )
    return reply.choices[0].message.content


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(f'Error: Put one question in double quotes: python {Path(__file__).name} "Your question"')
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # so an old Windows terminal can show Hindi
    try:
        print(answer(sys.argv[1]))
    except OpenAIError as err:
        sys.exit(f"Error: {err}")
