
from collections import Counter

from modules.intelligence.text_processor import (
    clean_text,
    split_sentences,
    extract_words
)


STOP_WORDS = {
    "the", "a", "an", "and", "or", "but",
    "is", "are", "was", "were", "be", "been",
    "to", "of", "in", "on", "at", "for",
    "with", "by", "from", "as", "it", "this",
    "that", "these", "those", "i", "we", "you",
    "he", "she", "they", "my", "our", "your",
    "their", "his", "her", "me", "us", "them",
    "will", "would", "could", "should", "can",
    "do", "does", "did", "have", "has", "had",
    "not", "no", "so", "if", "then", "than",
    "there", "here", "also", "very", "just"
}


def is_heading(sentence):
    """
    Identify short heading-like lines that should not
    consume space in the generated summary.
    """
    sentence = sentence.strip()

    if not sentence:
        return True

    if sentence.endswith(":"):
        words = extract_words(sentence)
        return len(words) <= 8

    return False


def score_sentences(sentences):
    """
    Calculate sentence importance using meaningful
    word frequency and sentence position.
    """
    if not sentences:
        return []

    sentence_words = [
        [
            word for word in extract_words(sentence)
            if word not in STOP_WORDS
        ]
        for sentence in sentences
    ]

    frequencies = Counter(
        word
        for words in sentence_words
        for word in words
    )

    scores = []

    for index, words in enumerate(sentence_words):
        if not words:
            scores.append(0.0)
            continue

        frequency_score = sum(
            frequencies[word] for word in words
        ) / len(words)

        position_bonus = 1 / (index + 1) * 0.15

        scores.append(
            frequency_score + position_bonus
        )

    return scores


def summarize(text, max_sentences=3):
    """
    Generate an offline extractive summary.

    Removes short headings before selecting important
    sentences and preserves their original order.
    """
    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not isinstance(max_sentences, int) or isinstance(
        max_sentences, bool
    ) or max_sentences < 1:
        raise ValueError(
            "max_sentences must be a positive integer."
        )

    cleaned = clean_text(text)

    if not cleaned:
        return ""

    sentences = split_sentences(cleaned)

    # Exclude headings such as "Things to do:".
    sentences = [
        sentence
        for sentence in sentences
        if not is_heading(sentence)
    ]

    if not sentences:
        return ""

    if len(sentences) <= max_sentences:
        return " ".join(sentences)

    scores = score_sentences(sentences)

    ranked_indices = sorted(
        range(len(sentences)),
        key=lambda index: scores[index],
        reverse=True
    )

    selected_indices = sorted(
        ranked_indices[:max_sentences]
    )

    return " ".join(
        sentences[index]
        for index in selected_indices
    )
