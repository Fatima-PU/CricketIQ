"""Tiny invented inputs to test time and identity handling."""
from dataclasses import replace
import pytest
from backend.prematch import Game, TEAMS, pair, vector, split

A, B, C = TEAMS[:3]
G = [Game("1", "2023-02-01", A, B, A), Game("2", "2024-01-01", A, C, C),
     Game("3", "2024-01-01", A, B, B), Game("4", "2025-02-01", A, B, A)]


def test_current_future_and_same_day_edits_cannot_leak():
    changed = [G[0]] + [replace(g, winner=g.b if g.y else g.a) for g in G[1:]]
    for g in G[:3]:
        assert vector(G, g.a, g.b, g.day) == vector(changed, g.a, g.b, g.day)
    assert vector(G, A, B, G[2].day)[1]["games"] == 1
    assert vector(G, A, B, G[3].day) != vector(changed, A, B, G[3].day)


def test_order_and_cold_start():
    assert vector(G, A, B, G[0].day)[0] == [0]*6
    assert vector(G, B, A, G[3].day) == vector(reversed(G), A, B, G[3].day)
    with pytest.raises(ValueError):
        pair(A,A)
    with pytest.raises(ValueError):
        pair(A,"Unknown")


def test_calendar_blocks():
    assert [split(g.day) for g in G] == ["train", "validation", "validation", "test"]
    assert split("2025-01-01") == "test"
    assert split("2024-12-31") == "validation"
