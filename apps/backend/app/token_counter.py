"""Lightweight token counting utility for cost estimation and limits.

Uses a simple heuristic (words + punctuation) that approximates GPT-style
tokenization well enough for quota and cost display purposes.
"""
from __future__ import annotations

import re


def count_tokens(text: str) -> int:
    """Estimate the number of tokens in a string.

    Heuristic: split on whitespace and common punctuation, counting each
    word as ~1 token and adding tokens for sub-word punctuation.
    """
    if not text:
        return 0
    # Normalize whitespace
    cleaned = re.sub(r"\s+", " ", text.strip())
    # Words
    words = re.findall(r"\b\w+\b", cleaned)
    word_tokens = len(words)
    # Punctuation tokens (rough approximation)
    punctuation = len(re.findall(r"[^\w\s]", text))
    return word_tokens + punctuation


def estimate_cost(prompt_tokens: int, completion_tokens: int, price_per_1k: float = 0.01) -> float:
    """Estimate cost in USD for a request given a per-1k-token price."""
    total = prompt_tokens + completion_tokens
    return round(total / 1000 * price_per_1k, 6)
