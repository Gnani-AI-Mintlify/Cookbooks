"""The "before" app: a tiny help assistant that uses OpenAI.

    python3 app_before.py "Refund kitne din mein aayega?"
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

load_dotenv()
RULES = Path(__file__).with_name("system_prompt.txt").read_text(encoding="utf-8")

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY") or sys.exit("Error: Set OPENAI_API_KEY in your .env file."),
)


def answer(question: str) -> str:
    reply = client.chat.completions.create(
        model="gpt-4o-mini",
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
