#!/usr/bin/env python3
# tests/test_router.py
# Runs all 15+ required test messages and prints a results table.
# Usage: python tests/test_router.py

import sys
import os

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from router import classify_intent, route_and_respond, process_message

# ---------------------------------------------------------------------------
# Test messages as specified in the task requirements
# ---------------------------------------------------------------------------
TEST_MESSAGES = [
    # --- Clear intents ---
    ("how do i sort a list of objects in python?",           "code"),
    ("explain this sql query for me",                        "code"),
    ("This paragraph sounds awkward, can you help me fix it?","writing"),
    ("I'm preparing for a job interview, any tips?",          "career"),
    ("what's the average of these numbers: 12, 45, 23, 67, 34", "data"),
    # --- Ambiguous ---
    ("Help me make this better.",                            "unclear"),
    # --- Multi-intent ---
    ("I need to write a function that takes a user id and returns their profile, but also i need help with my resume.", "code"),  # code should dominate
    # --- Very short ---
    ("hey",                                                  "unclear"),
    # --- Out-of-scope (should be unclear) ---
    ("Can you write me a poem about clouds?",                "unclear"),
    # --- Writing ---
    ("Rewrite this sentence to be more professional.",        "writing"),
    ("My boss says my writing is too verbose.",               "writing"),
    # --- Career ---
    ("I'm not sure what to do with my career.",               "career"),
    ("How do I structure a cover letter?",                    "career"),
    # --- Data ---
    ("what is a pivot table",                                "data"),
    # --- Code with typo ---
    ("fxi thsi bug pls: for i in range(10) print(i)",        "code"),
    # --- Extra edge cases ---
    ("@data What is the median of 5, 10, 15, 20?",           "data"),   # manual override test
    ("classify my mood based on these sales numbers: 100, 80, 120, 70", "data"),
    ("My resume has too many bullet points, is that bad?",   "career"),
]


def run_tests():
    print("\n" + "="*80)
    print("  LLM PROMPT ROUTER — TEST SUITE")
    print("="*80)
    print(f"  Running {len(TEST_MESSAGES)} test messages...\n")

    passed   = 0
    failed   = 0
    results  = []

    for i, (message, expected) in enumerate(TEST_MESSAGES, 1):
        print(f"[{i:02d}] Testing: {message[:60]}")
        try:
            result     = process_message(message)
            got_intent = result["intent"]
            confidence = result["confidence"]

            match = (got_intent == expected)
            status = "✅ PASS" if match else "⚠️  MISMATCH"

            if match:
                passed += 1
            else:
                failed += 1

            results.append({
                "message":    message,
                "expected":   expected,
                "got":        got_intent,
                "confidence": confidence,
                "pass":       match,
            })

            print(f"      Expected: {expected:<10}  Got: {got_intent:<10}  Confidence: {confidence:.2f}  {status}")
            print(f"      Response preview: {result['final_response'][:100].strip()}...\n")

        except Exception as exc:
            failed += 1
            print(f"      ❌ ERROR: {exc}\n")

    # Summary
    print("="*80)
    print(f"  RESULTS: {passed} passed / {failed} mismatched (mismatches may be LLM judgment calls)")
    print("="*80)
    print("\n  Note: 'MISMATCH' for ambiguous messages is expected — LLM judgment may differ.")
    print("  All entries have been written to logs/route_log.jsonl\n")


if __name__ == "__main__":
    run_tests()
