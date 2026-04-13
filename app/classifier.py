"""
GovernAI Classifier — v1: Rule/keyword based (fast, zero-latency)
Architecture is ready to swap in an ML classifier at v2.
"""

from dataclasses import dataclass, field
from typing import Literal
import re


SensitivityLevel = Literal["STANDARD", "RESTRICTED", "SENSITIVE", "BLOCKED"]


@dataclass
class Classification:
    level: SensitivityLevel
    categories: list[str]
    confidence: float
    reason: str


# ---------------------------------------------------------------------------
# Rule definitions — customizable per industry / client
# Each rule: (regex_pattern, category_label, sensitivity_level, weight)
# ---------------------------------------------------------------------------
RULES: list[tuple[str, str, SensitivityLevel, float]] = [
    # === BLOCKED ===
    (r"\bpassword[s]?\b|\bapi[_\s]?key\b|\bsecret[_\s]?key\b", "credentials", "BLOCKED", 1.0),
    (r"\bssh[_\s]?key\b|\bprivate[_\s]?key\b", "credentials", "BLOCKED", 1.0),

    # === SENSITIVE ===
    (r"\bcontract\b|\bnda\b|\bconfidential\b", "legal", "SENSITIVE", 0.9),
    (r"\bterm[s]?\s+of\s+(service|sale)\b|\blicense\s+agreement\b", "legal", "SENSITIVE", 0.9),
    (r"\bm&a\b|\bmerger\b|\bacquisition\b|\bdue\s+diligence\b", "M&A", "SENSITIVE", 0.95),
    (r"\bvaluation\b|\bdeal\s+price\b|\bloi\b|\bletter\s+of\s+intent\b", "M&A", "SENSITIVE", 0.95),
    (r"\bfinancial\s+model\b|\bpnl\b|\bp&l\b|\bbalance\s+sheet\b", "finance", "SENSITIVE", 0.85),
    (r"\bsalary\b|\bcompensation\b|\bpayroll\b", "hr_confidential", "SENSITIVE", 0.85),
    (r"\bstrateg(y|ic)\b.*\bconfidential\b|\binternal\s+roadmap\b", "strategy", "SENSITIVE", 0.8),

    # === RESTRICTED ===
    (r"\b(ssn|social\s+security|passport\s+number)\b", "PII", "RESTRICTED", 0.95),
    (r"\b(date\s+of\s+birth|dob|birth\s+date)\b", "PII", "RESTRICTED", 0.8),
    (r"\b(home\s+address|personal\s+email)\b", "PII", "RESTRICTED", 0.8),
    (r"\bcustomer\s+(data|record|profile)\b|\bclient\s+(list|data)\b", "customer_data", "RESTRICTED", 0.85),
    (r"\bhealth\s+(record|data|information)\b|\bdiagnos(is|tic)\b", "health_data", "RESTRICTED", 0.9),
    (r"\bgdpr\b|\bdpd[pr]\b|\bpersonal\s+data\b", "regulatory", "RESTRICTED", 0.8),

    # STANDARD — everything else defaults to STANDARD
]

# Sensitivity hierarchy for escalation
_LEVEL_ORDER = {"STANDARD": 0, "RESTRICTED": 1, "SENSITIVE": 2, "BLOCKED": 3}


def classify_prompt(text: str) -> Classification:
    """
    Classify a prompt's sensitivity level using rule-based matching.
    Returns Classification with level, matched categories, confidence, and reason.

    Design: deterministic, <1ms, no external calls.
    Future v2: replace or augment with fine-tuned classifier model.
    """
    text_lower = text.lower()

    matched_categories: list[str] = []
    highest_level: SensitivityLevel = "STANDARD"
    highest_confidence = 0.5
    reasons: list[str] = []

    for pattern, category, level, weight in RULES:
        if re.search(pattern, text_lower):
            matched_categories.append(category)
            reasons.append(f"{category} ({level})")

            # Escalate to higher sensitivity if needed
            if _LEVEL_ORDER[level] > _LEVEL_ORDER[highest_level]:
                highest_level = level
                highest_confidence = weight
            elif _LEVEL_ORDER[level] == _LEVEL_ORDER[highest_level]:
                highest_confidence = max(highest_confidence, weight)

    # Deduplicate categories
    matched_categories = list(dict.fromkeys(matched_categories))

    if not matched_categories:
        return Classification(
            level="STANDARD",
            categories=[],
            confidence=0.95,
            reason="No sensitive patterns detected"
        )

    return Classification(
        level=highest_level,
        categories=matched_categories,
        confidence=highest_confidence,
        reason=f"Matched: {', '.join(reasons[:3])}"
    )


# ---------------------------------------------------------------------------
# Quick self-test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    tests = [
        "Can you summarize the latest trends in renewable energy?",
        "Review this NDA contract and flag unusual clauses",
        "The customer's date of birth is 1985-03-12 and SSN is 123-45-6789",
        "Analyze our M&A valuation for the acquisition target",
        "My API key is sk-abc123, please help me debug this",
    ]
    for t in tests:
        c = classify_prompt(t)
        print(f"[{c.level:10s}] {t[:60]}")
        if c.categories:
            print(f"             → {c.categories} | confidence: {c.confidence}")
