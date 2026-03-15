from __future__ import annotations

import re
from pathlib import Path

STOP_WORDS = {
    "и",
    "в",
    "во",
    "на",
    "с",
    "со",
    "по",
    "к",
    "из",
    "за",
    "для",
    "как",
    "что",
    "это",
    "или",
    "при",
    "не",
    "от",
    "до",
    "ли",
    "а",
    "но",
}


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def markdown_to_text(raw_text: str) -> str:
    text = re.sub(r"```.*?```", " ", raw_text, flags=re.DOTALL)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*+]\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+\.\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\|", " ", text)
    return normalize_whitespace(text)


def extract_title(raw_text: str, path: Path) -> str:
    for line in raw_text.splitlines():
        stripped = line.strip().lstrip("#").strip()
        if stripped:
            return stripped
    return path.stem.replace("_", " ").replace("-", " ").title()


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    cleaned = normalize_whitespace(text)
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: list[str] = []
    start = 0
    text_length = len(cleaned)

    while start < text_length:
        end = min(text_length, start + chunk_size)
        if end < text_length:
            sentence_boundary = cleaned.rfind(". ", start, end)
            question_boundary = cleaned.rfind("? ", start, end)
            exclamation_boundary = cleaned.rfind("! ", start, end)
            best_boundary = max(sentence_boundary, question_boundary, exclamation_boundary)
            if best_boundary > start + chunk_size // 2:
                end = best_boundary + 1

        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= text_length:
            break
        start = max(0, end - overlap)

    return chunks


def keyword_tokens(text: str) -> list[str]:
    tokens = re.findall(r"[A-Za-zА-Яа-я0-9_/-]{2,}", text.lower())
    return [token for token in tokens if token not in STOP_WORDS]


def score_text_relevance(query: str, text: str) -> float:
    query_tokens = set(keyword_tokens(query))
    if not query_tokens:
        return 0.0

    text_tokens = set(keyword_tokens(text))
    overlap = len(query_tokens & text_tokens) / len(query_tokens)
    phrase_bonus = 0.0
    lowered_text = text.lower()
    if any(token in lowered_text for token in query_tokens):
        phrase_bonus = 0.15
    return min(1.0, overlap + phrase_bonus)


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", normalize_whitespace(text))
    return [part.strip() for part in parts if part.strip()]


def make_snippet(text: str, query: str, max_length: int = 220) -> str:
    cleaned = normalize_whitespace(text)
    lowered = cleaned.lower()
    for token in keyword_tokens(query):
        index = lowered.find(token)
        if index >= 0:
            start = max(0, index - max_length // 3)
            end = min(len(cleaned), start + max_length)
            snippet = cleaned[start:end].strip()
            if start > 0:
                snippet = "..." + snippet
            if end < len(cleaned):
                snippet += "..."
            return snippet
    return cleaned[:max_length].strip() + ("..." if len(cleaned) > max_length else "")


def select_relevant_sentences(query: str, passages: list[str], limit: int) -> list[str]:
    ranked: list[tuple[float, str]] = []
    seen: set[str] = set()
    for passage in passages:
        for sentence in split_sentences(passage):
            if len(sentence) < 25:
                continue
            normalized = sentence.lower()
            if normalized in seen:
                continue
            seen.add(normalized)
            score = score_text_relevance(query, sentence)
            ranked.append((score, sentence))

    ranked.sort(key=lambda item: (item[0], len(item[1])), reverse=True)
    return [sentence for _score, sentence in ranked[:limit]]
