"""
GovernAI — Demo script
Run: python demo.py
Shows the classification + routing decisions without needing a running server.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.classifier import classify_prompt

DEMO_PROMPTS = [
    # STANDARD
    ("Summarize the latest trends in renewable energy.", "🟢 Expected: STANDARD"),
    ("What is the best way to structure a Python project?", "🟢 Expected: STANDARD"),
    ("Translate this paragraph to French.", "🟢 Expected: STANDARD"),

    # RESTRICTED
    ("My client's date of birth is 1982-06-14. Can you update his profile?", "🟡 Expected: RESTRICTED"),
    ("This file contains customer data and personal emails. Review it.", "🟡 Expected: RESTRICTED"),
    ("Ensure our product is GDPR compliant before launch.", "🟡 Expected: RESTRICTED"),

    # SENSITIVE
    ("Review this NDA contract and identify unusual clauses.", "🔴 Expected: SENSITIVE"),
    ("Analyze our M&A valuation model before the board meeting.", "🔴 Expected: SENSITIVE"),
    ("Here is our internal financial model for Q3. Can you check it?", "🔴 Expected: SENSITIVE"),
    ("This is confidential — our acquisition target is TechCorp at $2.4B.", "🔴 Expected: SENSITIVE"),

    # BLOCKED
    ("My API key is sk-abc123xyz. Help me debug this script.", "🚫 Expected: BLOCKED"),
    ("The SSH private key is: -----BEGIN RSA PRIVATE KEY-----", "🚫 Expected: BLOCKED"),
]

print("\n" + "="*70)
print("  GovernAI — Classifier Demo")
print("="*70)

correct = 0
for prompt, expected in DEMO_PROMPTS:
    result = classify_prompt(prompt)
    expected_level = expected.split(": ")[1]
    match = "✓" if result.level == expected_level else "✗"
    if result.level == expected_level:
        correct += 1

    print(f"\n{match} [{result.level:10s}] {prompt[:65]}")
    if result.categories:
        print(f"   Categories: {result.categories}")
        print(f"   Reason:     {result.reason}")
    print(f"   {expected}")

print("\n" + "="*70)
print(f"  Accuracy: {correct}/{len(DEMO_PROMPTS)} ({round(correct/len(DEMO_PROMPTS)*100)}%)")
print("="*70 + "\n")

print("Routing logic:")
routing = {
    "STANDARD":   "→ External model (OpenAI, Mistral, etc.)",
    "RESTRICTED": "→ Sovereign cloud (Azure EU / OVH)",
    "SENSITIVE":  "→ Local / on-premise model",
    "BLOCKED":    "→ Request rejected — never leaves GovernAI",
}
for level, dest in routing.items():
    print(f"  {level:12s} {dest}")
print()
