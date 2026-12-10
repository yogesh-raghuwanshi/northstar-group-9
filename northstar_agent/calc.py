"""Arithmetic runs in code. The model only explains the numbers."""

from __future__ import annotations


def available(on_hand: int, allocated: int) -> int:
    return on_hand - allocated


def shortage(ordered: int, available_qty: int) -> int:
    return max(ordered - available_qty, 0)
