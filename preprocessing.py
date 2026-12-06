"""
preprocessing.py
================
The ONE place where SMS text is cleaned.

Both the Jupyter notebook (training) and the Streamlit app (new user input)
import `clean_text` from here, so a message is ALWAYS cleaned in exactly the
same way. If training and prediction used different cleaning, the model would
see "foreign" text at prediction time and perform worse.

Lecture 3 concepts implemented here
-----------------------------------
* Regular expressions (re.compile / sub / findall)  -> URLs, e-mails, phone numbers,
  money, numbers, punctuation, extra whitespace
* Case folding (lower-casing)
* Tokenization (regex tokenizer)
* Stop-word removal
* Stemming (Porter) and Lemmatization (WordNet)
"""

import re
from functools import lru_cache


EMAIL_RE = re.compile(r"[\w.\-]+@[\w\-]+(?:\.[\w\-]+)+")

URL_RE = re.compile(
    r"(?:https?://|www\.)\S+"
    r"|\b[\w\-]+(?:\.[\w\-]+)*\.(?:com|co\.uk|org\.uk|org|net|info|biz|uk)\b\S*",
    re.IGNORECASE,
)

PHONE_RE = re.compile(
    r"(?<!\d)\+?\d{10,14}(?!\d)"
    r"|(?<!\d)\(?\d{3,5}\)?[\s\-.]\d{3}[\s\-.]\d{3,4}(?!\d)"
)

# Money: "£900", "$1,000.50", "150p", "5 pounds".
# The CSV was saved in latin-1, so "£" sometimes appears as "å£" or "Â£";
# we allow that optional extra character in front of the currency symbol.
MONEY_RE = re.compile(
    r"[åÂ]?[£$€]\s?\d[\d,]*(?:\.\d+)?(?:k|m)?"          # symbol + amount
    r"|\b\d[\d,]*(?:\.\d+)?p\b"                          # pence: 150p
    r"|\b\d[\d,]*(?:\.\d+)?\s?(?:pence|pounds?|gbp|usd|dollars?|euros?)\b",
    re.IGNORECASE,
)
LONE_CURRENCY_RE = re.compile(r"[åÂ]?[£$€]")             # a currency symbol with no number
NUMBER_RE = re.compile(r"\d+")                            # any remaining digits

APOSTROPHE_RE = re.compile(r"['’`´]")                     # don't -> dont
NON_LETTER_RE = re.compile(r"[^a-z\s]")                   # everything that is not a-z or space
SPACES_RE = re.compile(r"\s+")                            # runs of whitespace
TOKEN_RE = re.compile(r"[a-z]+")                          # tokenizer: runs of letters
ALL_CAPS_RE = re.compile(r"\b[A-Z]{3,}\b")                # e.g. FREE, WINNER, URGENT

# Placeholder words. They replace the *value* but keep the *signal*:
# every phone number becomes "phonetoken", so the model learns
# "a phone number is present" instead of seeing 600 different rare numbers.
URL_TOKEN, EMAIL_TOKEN, PHONE_TOKEN = "urltoken", "emailtoken", "phonetoken"
MONEY_TOKEN, NUM_TOKEN, CAPS_TOKEN = "moneytoken", "numtoken", "capstoken"
CAPS_MIN_WORDS = 2   # add "capstoken" if the message has >= 2 ALL-CAPS words

# ---------------------------------------------------------------------------
# 2. CONFIGURATION
# ---------------------------------------------------------------------------
DEFAULT_CONFIG = {
    "placeholders": True,    # replace URL/phone/money/number with tokens (False = just delete them)
    "stopwords": True,       # remove English stop words
    "normalizer": "lemma",   # "none" | "stem" | "lemma"
    "caps_token": False,     # add "capstoken" when the message SHOUTS (case-folding would lose this)
}


# ---------------------------------------------------------------------------
# 3. NLTK RESOURCES (loaded lazily, downloaded automatically if missing)
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def get_stopwords():
    """NLTK English stop words (+ the same words without apostrophes)."""
    import nltk
    from nltk.corpus import stopwords
    try:
        words = stopwords.words("english")
    except LookupError:
        nltk.download("stopwords", quiet=True)
        words = stopwords.words("english")
    # Our cleaning removes apostrophes ("don't" -> "dont"), so add those forms too.
    return frozenset(words) | {w.replace("'", "") for w in words}


@lru_cache(maxsize=1)
def get_stemmer():
    from nltk.stem import PorterStemmer
    return PorterStemmer()


@lru_cache(maxsize=1)
def get_lemmatizer():
    import nltk
    from nltk.stem import WordNetLemmatizer
    lemmatizer = WordNetLemmatizer()
    try:
        lemmatizer.lemmatize("cars")
    except LookupError:
        nltk.download("wordnet", quiet=True)
        nltk.download("omw-1.4", quiet=True)
    return lemmatizer


@lru_cache(maxsize=None)
def stem_word(word):
    return get_stemmer().stem(word)


@lru_cache(maxsize=None)
def lemmatize_word(word):
    # No POS tagger here, so try "verb" first (winning -> win, was -> be)
    # and then "noun" (prizes -> prize). Simple but effective for short SMS text.
    lemmatizer = get_lemmatizer()
    return lemmatizer.lemmatize(lemmatizer.lemmatize(word, pos="v"), pos="n")


# ---------------------------------------------------------------------------
# 4. INDIVIDUAL STEPS (each one is small so you can explain it on its own)
# ---------------------------------------------------------------------------
def replace_patterns(text, use_placeholders=True):
    """Step 1 - regex: replace e-mails, URLs, phone numbers, money and numbers."""
    if use_placeholders:
        text = EMAIL_RE.sub(f" {EMAIL_TOKEN} ", text)
        text = URL_RE.sub(f" {URL_TOKEN} ", text)
        text = PHONE_RE.sub(f" {PHONE_TOKEN} ", text)
        text = MONEY_RE.sub(f" {MONEY_TOKEN} ", text)
        text = LONE_CURRENCY_RE.sub(f" {MONEY_TOKEN} ", text)
        text = NUMBER_RE.sub(f" {NUM_TOKEN} ", text)
    return text


def count_caps_words(text):
    """How many ALL-CAPS words (3+ letters) does the message contain?"""
    return len(ALL_CAPS_RE.findall(text))


def case_fold(text):
    """Step 2 - case folding: reduce all letters to lower case."""
    return text.lower()


def regex_clean(text):
    """Step 3 - regex: drop apostrophes, punctuation, symbols, then squeeze whitespace."""
    text = APOSTROPHE_RE.sub("", text)
    text = NON_LETTER_RE.sub(" ", text)
    return SPACES_RE.sub(" ", text).strip()


def tokenize(text):
    """Step 4 - tokenization: split the cleaned text into word tokens."""
    return TOKEN_RE.findall(text)


def remove_stopwords(tokens):
    """Step 5 - drop very common words (the, is, to, ...)."""
    stop = get_stopwords()
    return [t for t in tokens if t not in stop]


def normalize_tokens(tokens, normalizer):
    """Step 6 - stemming or lemmatization (or nothing)."""
    if normalizer == "stem":
        return [stem_word(t) for t in tokens]
    if normalizer == "lemma":
        return [lemmatize_word(t) for t in tokens]
    return list(tokens)


# ---------------------------------------------------------------------------
# 5. FULL PIPELINE
# ---------------------------------------------------------------------------
def preprocess_steps(text, placeholders=True, stopwords=True, normalizer="lemma", caps_token=False):
    """
    Run the pipeline and return EVERY intermediate result as a list of
    (step_name, value). Used for demonstrations. clean_text() uses the very
    same function, so the demo can never differ from the real pipeline.
    """
    if normalizer not in ("none", "stem", "lemma"):
        raise ValueError("normalizer must be 'none', 'stem' or 'lemma'")
    if not isinstance(text, str):
        text = "" if text is None else str(text)

    steps = [("Original message", text)]

    current = replace_patterns(text, placeholders)
    if placeholders:
        steps.append(("1. Regex placeholders (URL, phone, money, number)", current))

    n_caps = count_caps_words(current)          # measured BEFORE lower-casing
    current = case_fold(current)
    steps.append(("2. Case folding (lowercase)", current))

    current = regex_clean(current)
    steps.append(("3. Regex cleaning (punctuation, extra spaces)", current))

    tokens = tokenize(current)
    steps.append(("4. Tokenization", tokens))

    if stopwords:
        tokens = remove_stopwords(tokens)
        steps.append(("5. Stop-word removal", tokens))

    if normalizer != "none":
        tokens = normalize_tokens(tokens, normalizer)
        label = "6. Stemming (Porter)" if normalizer == "stem" else "6. Lemmatization (WordNet)"
        steps.append((label, tokens))

    if caps_token and n_caps >= CAPS_MIN_WORDS:
        tokens = tokens + [CAPS_TOKEN]
        steps.append(("7. ALL-CAPS flag added", tokens))

    steps.append(("FINAL clean_text", " ".join(tokens)))
    return steps


def clean_text(text, placeholders=True, stopwords=True, normalizer="lemma", caps_token=False):
    """Clean one message and return a single string of space-separated tokens."""
    return preprocess_steps(text, placeholders, stopwords, normalizer, caps_token)[-1][1]
