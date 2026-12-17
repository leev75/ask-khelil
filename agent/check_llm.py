"""Check that your free LLM key works.

uv run python -m agent.check_llm
"""

from __future__ import annotations

import sys

from agent.llm import generate, providers


def main() -> int:
    try:
        for p in providers():
            print(f"Found {p.name} provider: {p.model} at {p.base_url}")
        reply = generate(
            [{"role": "user", "content": "Reply with exactly: Ask Khelil is connected."}]
        )
    except RuntimeError as err:
        print(f"Not working yet:\n{err}", file=sys.stderr)
        return 1
    print(f"Model replied: {reply.content}")
    print("Your LLM key works.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
