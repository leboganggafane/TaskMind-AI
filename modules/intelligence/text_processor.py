
import re
from typing import List


BULLET_PATTERN = re.compile(
    r"^\s*(?:[-*•▪◦]|\d+[.)])\s*"
)


def clean_text(text: str) -> str:
    """
    Clean and normalise user-provided text.

    Preserves line boundaries so that separate list items
    remain distinguishable during analysis.
    """
    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    text = text.replace("\r\n", "\n").replace("\r", "\n")

    cleaned_lines = []

    for line in text.split("\n"):
        line = line.strip()

        # Remove common list markers without removing content.
        line = BULLET_PATTERN.sub("", line)

        cleaned_lines.append(line)

    text = "\n".join(cleaned_lines)

    # Reduce excessive blank lines.
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def split_sentences(text: str) -> List[str]:
    """
    Split text into individual sentences and list items.

    New lines are treated as boundaries, while punctuation
    also separates sentences within a line.
    """
    cleaned = clean_text(text)

    if not cleaned:
        return []

    sentences = []

    for line in cleaned.splitlines():
        line = line.strip()

        if not line:
            continue

        parts = re.split(r"(?<=[.!?])\s+", line)

        sentences.extend(
            part.strip()
            for part in parts
            if part.strip()
        )

    return sentences


def extract_words(text: str) -> List[str]:
    """
    Extract normalised words for basic text analysis.
    """
    cleaned = clean_text(text)

    return re.findall(
        r"\b[\w']+\b",
        cleaned.lower()
    )


def word_count(text: str) -> int:
    """
    Return the number of words in a note.
    """
    return len(extract_words(text))
