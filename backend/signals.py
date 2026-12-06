"""
Signal detection and highlighting for SMS messages.
Uses the compiled regexes from preprocessing.py to find patterns in the ORIGINAL text.
"""
import preprocessing as pp


def detect_signals(text: str) -> dict:
    """
    Detect spam signals in the original text using preprocessing regexes.
    Returns counts and lists of detected patterns.
    """
    # Phone numbers
    phone_matches = list(pp.PHONE_RE.finditer(text))
    # Money amounts
    money_matches = list(pp.MONEY_RE.finditer(text))
    # Lone currency symbols
    lone_currency_matches = list(pp.LONE_CURRENCY_RE.finditer(text))
    # URLs
    url_matches = list(pp.URL_RE.finditer(text))
    # Emails
    email_matches = list(pp.EMAIL_RE.finditer(text))
    # ALL-CAPS words (3+ letters)
    caps_matches = list(pp.ALL_CAPS_RE.finditer(text))
    # Exclamation marks
    exclamation_count = text.count('!')
    # Digit count
    digit_count = sum(1 for ch in text if ch.isdigit())

    return {
        "phone_numbers": len(phone_matches),
        "money_amounts": len(money_matches) + len(lone_currency_matches),
        "urls": len(url_matches),
        "emails": len(email_matches),
        "all_caps_words": [m.group() for m in caps_matches],
        "exclamation_marks": exclamation_count,
        "digit_count": digit_count,
    }


def generate_highlights(text: str) -> list:
    """
    Generate highlight spans for the original text.
    Each highlight: {start, end, type, text}
    Types: 'phone', 'money', 'url', 'email', 'caps', 'exclamation'
    """
    highlights = []

    # Phone numbers
    for m in pp.PHONE_RE.finditer(text):
        highlights.append({
            "start": m.start(),
            "end": m.end(),
            "type": "phone",
            "text": m.group()
        })

    # Money amounts (including lone currency symbols)
    for m in pp.MONEY_RE.finditer(text):
        highlights.append({
            "start": m.start(),
            "end": m.end(),
            "type": "money",
            "text": m.group()
        })
    for m in pp.LONE_CURRENCY_RE.finditer(text):
        highlights.append({
            "start": m.start(),
            "end": m.end(),
            "type": "money",
            "text": m.group()
        })

    # URLs
    for m in pp.URL_RE.finditer(text):
        highlights.append({
            "start": m.start(),
            "end": m.end(),
            "type": "url",
            "text": m.group()
        })

    # Emails
    for m in pp.EMAIL_RE.finditer(text):
        highlights.append({
            "start": m.start(),
            "end": m.end(),
            "type": "email",
            "text": m.group()
        })

    # ALL-CAPS words
    for m in pp.ALL_CAPS_RE.finditer(text):
        highlights.append({
            "start": m.start(),
            "end": m.end(),
            "type": "caps",
            "text": m.group()
        })

    # Exclamation marks (individual)
    for i, ch in enumerate(text):
        if ch == '!':
            highlights.append({
                "start": i,
                "end": i + 1,
                "type": "exclamation",
                "text": "!"
            })

    # Sort by start position for consistent rendering
    highlights.sort(key=lambda h: h["start"])
    return highlights


def count_tokens_before_after(text: str, config: dict) -> dict:
    """
    Count tokens before and after cleaning.
    Before: simple word split on original text.
    After: tokens from clean_text.
    """
    # Simple tokenization for "before" count (words + numbers)
    import re
    before_tokens = re.findall(r'\S+', text)
    before_count = len(before_tokens)

    # After cleaning
    cleaned = pp.clean_text(text, **config)
    after_tokens = cleaned.split() if cleaned.strip() else []
    after_count = len(after_tokens)

    return {
        "before_cleaning": before_count,
        "after_cleaning": after_count
    }