"""Unit tests for token counting and cost estimation utilities."""
from __future__ import annotations

from app.token_counter import count_tokens, estimate_cost


def test_count_tokens_empty() -> None:
    assert count_tokens("") == 0
    assert count_tokens("   ") == 0


def test_count_tokens_basic() -> None:
    # "Hello world" -> 2 word tokens
    assert count_tokens("Hello world") == 2
    # punctuation adds tokens
    assert count_tokens("Hello, world!") >= 4


def test_estimate_cost() -> None:
    cost = estimate_cost(1000, 500, price_per_1k=0.01)
    assert cost == 0.015
