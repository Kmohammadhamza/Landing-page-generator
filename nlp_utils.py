"""Text processing helpers. Uses NLTK if installed, otherwise plain Python."""
import re
from collections import Counter

try:
    from nltk.tokenize import wordpunct_tokenize  # needs no extra downloads
    NLP_BACKEND = "nltk"
except ImportError:
    wordpunct_tokenize = None
    NLP_BACKEND = "regex"

STOPWORDS = set("a an and are as at be by for from how in is it of on or our that the "
                "this to we with you your without".split())
SMALL_WORDS = {"a", "an", "and", "at", "by", "for", "in", "of", "on", "or", "the", "to"}


def clean(text):
    """Trim, collapse spaces and drop trailing punctuation."""
    return re.sub(r"\s+", " ", str(text)).strip().rstrip(".!?,;:")


def tokenize(text):
    """Lower-case word tokens."""
    if wordpunct_tokenize:
        return [t.lower() for t in wordpunct_tokenize(text) if t.isalnum()]
    return re.findall(r"[a-z0-9]+", text.lower())


def keywords(text, n=5):
    """Most frequent words, ignoring stopwords."""
    words = [w for w in tokenize(text) if w not in STOPWORDS and len(w) > 2]
    return [w for w, _ in Counter(words).most_common(n)]


def title_case(text):
    """Title case that keeps "Team's", "AI" and short words correct."""
    out = []
    for i, word in enumerate(text.split()):
        if i and word.lower() in SMALL_WORDS:
            out.append(word.lower())
        else:
            out.append(word[0].upper() + word[1:])
    return " ".join(out)


def _syllables(word):
    groups = re.findall(r"[aeiouy]+", word.lower())
    count = len(groups)
    if word.lower().endswith("e") and count > 1:
        count -= 1
    return max(count, 1)


def reading_ease(text):
    """Flesch Reading Ease (higher means easier)."""
    words = re.findall(r"[A-Za-z]+", text)
    if not words:
        return 0.0
    sentences = max(len(re.findall(r"[.!?]+", text)), 1)
    syllables = sum(_syllables(w) for w in words)
    return 206.835 - 1.015 * len(words) / sentences - 84.6 * syllables / len(words)
