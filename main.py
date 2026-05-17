#!/usr/bin/env python3
# main.py — Command-Line Interface for the LLM Prompt Router
#
# Usage:
#   Interactive mode:   python main.py
#   Single message:     python main.py "how do I sort a list in Python?"
#   Show log:           python main.py --show-log

import sys
import os

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

# Ensure src/ is on the path when running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from router import process_message, LOG_FILE


BANNER = """
╔══════════════════════════════════════════════════════════════╗
║           🤖  LLM-Powered Intent Router  v1.0               ║
║  Experts: Code | Data | Writing | Career | (Unclear → ask)  ║
║  Tip: Prefix with @code, @data, @writing, @career to skip   ║
║       the classifier and route directly.                      ║
║  Type 'exit' or Ctrl-C to quit.                              ║
╚══════════════════════════════════════════════════════════════╝
"""


def _badge(intent: str) -> str:
    icons = {
        "code":    "🧑‍💻 CODE",
        "data":    "📊 DATA",
        "writing": "✍️  WRITING",
        "career":  "💼 CAREER",
        "unclear": "🤔 UNCLEAR",
    }
    return icons.get(intent, f"❓ {intent.upper()}")


def run_single(message: str):
    """Process one message and print the result."""
    print(f"\n📨 Message: {message}")
    print("─" * 64)
    result = process_message(message)
    print(f"  Intent    : {_badge(result['intent'])}  (confidence: {result['confidence']:.2f})")
    print(f"  Response  :\n")
    print(result["final_response"])
    print("─" * 64)


def show_log():
    """Pretty-print the last 10 entries from route_log.jsonl."""
    import json
    if not os.path.exists(LOG_FILE):
        print("[INFO] No log file found yet. Run some messages first.")
        return
    with open(LOG_FILE, "r") as f:
        lines = f.readlines()
    print(f"\n📋 Last {min(10, len(lines))} log entries from route_log.jsonl:\n")
    for line in lines[-10:]:
        try:
            entry = json.loads(line)
            print(f"  [{entry['timestamp']}]")
            print(f"    Message   : {entry['user_message'][:80]}")
            print(f"    Intent    : {entry['intent']}  ({entry['confidence']:.2f})")
            print(f"    Response  : {entry['final_response'][:120]}...")
            print()
        except Exception:
            pass


def interactive_loop():
    """Run an interactive REPL."""
    print(BANNER)
    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 Goodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "q"):
            print("👋 Goodbye!")
            break

        run_single(user_input)
        print()


if __name__ == "__main__":
    # Check for --show-log flag
    if "--show-log" in sys.argv:
        show_log()
        sys.exit(0)

    # If a message was passed as a CLI argument, process it once
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        run_single(" ".join(args))
    else:
        interactive_loop()
