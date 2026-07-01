from __future__ import annotations

import re
from collections import Counter


STOPWORDS = {
    "and",
    "or",
    "the",
    "a",
    "an",
    "to",
    "of",
    "for",
    "with",
    "in",
    "on",
    "by",
    "as",
    "is",
    "are",
    "be",
    "this",
    "that",
    "from",
    "you",
    "your",
    "we",
    "our",
    "will",
    "can",
    "using",
    "across",
    "role",
    "team",
}


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def normalize_token(token: str) -> str:
    return re.sub(r"[^a-z0-9+#./-]", "", token.lower()).strip("-")


def contains_phrase(text: str, phrase: str) -> bool:
    escaped = re.escape(phrase.lower())
    return bool(re.search(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", text.lower()))


def extract_keywords(text: str, *, limit: int = 30) -> list[str]:
    words = [normalize_token(word) for word in re.findall(r"[A-Za-z][A-Za-z0-9+#./-]+", text)]
    filtered = [
        word
        for word in words
        if len(word) > 2 and word not in STOPWORDS and not word.isdigit()
    ]
    counts = Counter(filtered)
    return [word for word, _ in counts.most_common(limit)]


def split_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def clamp_score(value: float) -> int:
    return max(0, min(100, round(value)))
