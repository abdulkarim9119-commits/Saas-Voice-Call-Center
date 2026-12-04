import re
from collections import Counter

TAXONOMY = {
    "Refunds": ("refund", "money back", "استرداد"),
    "Payments": ("payment", "charged", "charge", "دفع"),
    "Delivery": ("delivery", "order", "package", "توصيل"),
    "Technical support": ("app", "error", "broken", "خطأ"),
    "Account management": ("account", "cancel", "حساب", "إلغاء"),
}


def redact(text):
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[redacted]", text)
    text = re.sub(r"(?<!\w)\+?\d(?:[ -]?\d){5,}(?!\w)", "[redacted]", text)
    return re.sub(
        r"(?i)\b(password|passcode|pin|verification code)\s+(?:is\s+)?\S+",
        r"\1 [redacted]", text,
    )


def contains(text, terms):
    return any(re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text) for term in terms)


def analyze(segments):
    clean = []
    for segment in segments:
        text = redact(segment["text"])
        output = {**segment, "text": text}
        if segment["text"] != text:
            # Exact word tokens could reconstruct personal data removed from the text.
            output.pop("words", None)
        clean.append(output)
    issue_evidence = []
    sentiment = []
    for index, segment in enumerate(clean):
        value = segment["text"].lower()
        for category, terms in TAXONOMY.items():
            if contains(value, terms):
                issue_evidence.append({"category": category, "segment": index})
        if contains(value, ("angry", "upset", "frustrated", "unhappy", "غاضب")):
            sentiment.append({"label": "Negative expression", "segment": index})
        elif contains(value, ("thank you", "happy", "great", "شكرا")):
            sentiment.append({"label": "Positive expression", "segment": index})
    categories = Counter(item["category"] for item in issue_evidence)
    return {
        "segments": clean, "category": categories.most_common(1)[0][0] if categories else "Unclassified",
        "issue_evidence": issue_evidence, "sentiment": sentiment,
        "intent": categories.most_common(1)[0][0] + " inquiry" if categories else "Unknown",
        "resolution": "Unverified", "speaker_attribution": "Unavailable",
        "quality": {"status": "Human review required", "score": None},
        "compliance": {"status": "Unavailable without approved policies"},
        "method": "Deterministic transcript rules",
    }


def root_cause(category, count):
    if category not in TAXONOMY or count < 2:
        return []
    return [
        {"hypothesis": text, "status": "Proposed", "verification": check}
        for text, check in [
            (f"A process delay may be contributing to repeat {category.lower()} contacts.",
             "Compare the underlying ticket timestamps with the service target."),
            (f"Customer-facing instructions may be unclear for {category.lower()}.",
             "Compare transcript evidence with the guidance published when the calls occurred."),
        ]
    ]


SOLUTION_WEIGHTS = {"impact": .25, "risk_reduction": .20, "feasibility": .15,
               "cost_efficiency": .15, "speed": .10, "sustainability": .10, "alignment": .05}


def rank_solutions(criteria, weights=None):
    weights = weights if weights is not None else SOLUTION_WEIGHTS
    total = sum(weights.values())
    return sorted(
        [{"description": description, "score": round(sum(scores[key] * weight / total for key, weight in weights.items()), 3)}
         for description, scores in criteria.items()],
        key=lambda option: option["score"], reverse=True,
    )
