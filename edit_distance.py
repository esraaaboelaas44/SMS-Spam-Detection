"""
edit_distance.py
================
BONUS module: Minimum Edit Distance (Lecture 3).

Edit distance = the minimum number of single-character operations
(insertion, deletion, substitution) needed to turn one string into another.
Each operation costs 1, exactly like the dynamic-programming table in the lecture:

    D(i,j) = min( D(i-1,j-1) + (0 if s[i]==t[j] else 1),   # substitute / match
                  D(i-1,j)   + 1,                          # delete
                  D(i,j-1)   + 1 )                         # insert

Why it is a *bonus* and not part of the main model:
spammers sometimes disguise words ("fr33", "w1nner", "cl@im") to dodge filters.
Edit distance can recognise such look-alikes of known spam keywords.
The notebook tests how useful that idea is on this dataset.
"""

import re

# A few typical spam keywords (lower case)
SPAM_KEYWORDS = [
    "free", "win", "winner", "won", "prize", "claim", "urgent", "cash",
    "offer", "reward", "guaranteed", "congratulations", "txt", "call",
]


def edit_distance_table(source, target):
    """Return the full dynamic-programming table (list of rows).
    Rows follow `source`, columns follow `target` (row 0 / column 0 = empty string)."""
    rows, cols = len(source) + 1, len(target) + 1
    table = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        table[i][0] = i                      # i deletions turn source[:i] into ""
    for j in range(cols):
        table[0][j] = j                      # j insertions turn "" into target[:j]
    for i in range(1, rows):
        for j in range(1, cols):
            substitution_cost = 0 if source[i - 1] == target[j - 1] else 1
            table[i][j] = min(
                table[i - 1][j - 1] + substitution_cost,  # substitute (or match)
                table[i - 1][j] + 1,                      # delete
                table[i][j - 1] + 1,                      # insert
            )
    return table


def edit_distance(source, target):
    """Minimum edit distance between two strings."""
    return edit_distance_table(source, target)[-1][-1]


def is_disguised(token):
    """A token looks 'disguised' if letters are mixed with digits or symbols INSIDE it (fr33, cl@im)."""
    return bool(re.search(r"[a-z]", token)) and bool(re.search(r"[\d@$!|]", token))


def find_lookalikes(text, keywords=SPAM_KEYWORDS, max_distance=2, min_length=4):
    """
    Look for disguised words that are within `max_distance` edits of a spam keyword.
    Returns a list of (token, keyword, distance). Informational only: it does
    NOT change the model's prediction.
    """
    found = []
    for raw in text.split():
        token = raw.lower().strip(".,;:?!\"'()[]*-")   # ignore punctuation at the edges
        if len(token) < min_length or not is_disguised(token):
            continue
        best_keyword, best_distance = None, None
        for keyword in keywords:
            d = edit_distance(token, keyword)
            if best_distance is None or d < best_distance:
                best_keyword, best_distance = keyword, d
        if best_distance is not None and 0 < best_distance <= max_distance:
            found.append((token, best_keyword, best_distance))
    return found
