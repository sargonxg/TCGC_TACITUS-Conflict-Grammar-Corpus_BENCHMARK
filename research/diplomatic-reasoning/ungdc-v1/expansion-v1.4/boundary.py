"""Repair query spans at Unicode source boundaries; no source edits."""

import unicodedata


def word(c):
    return c.isalnum() or unicodedata.category(c).startswith("M") or c == "_"


def complete_span(text, start, end):
    if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(text):
        raise ValueError("invalid span")
    while start > 0 and word(text[start - 1]) and word(text[start]):
        start -= 1
    while end < len(text) and word(text[end - 1]) and word(text[end]):
        end += 1
    return start, end
