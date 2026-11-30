"""Tests for layout controls."""

from __future__ import annotations

from typing import TYPE_CHECKING

from apptk.layout.controls import UIContent

if TYPE_CHECKING:
    from apptk.formatted_text import StyleAndTextTuples


def _content(lines: list[StyleAndTextTuples]) -> UIContent:
    """Build a UIContent from a list of lines."""
    return UIContent(get_line=lambda i: lines[i], line_count=len(lines))


def test_graphic_positions_ignores_plain_styles() -> None:
    """Fragments without brackets contribute to the x position only."""
    content = _content(
        [
            [("class:a", "abc"), ("", "de")],
            [("class:b", "xy")],
        ]
    )
    assert content.graphic_positions == {}


def test_graphic_positions_finds_markers() -> None:
    """Graphic markers are reported at their content position."""
    content = _content(
        [
            [("", "ab"), ("[Graphic_foo]", ""), ("class:x", "cd")],
            [("class:y", "ef"), ("[Graphic_bar]", "")],
        ]
    )
    positions = content.graphic_positions
    assert (positions["foo"].x, positions["foo"].y) == (2, 0)
    assert (positions["bar"].x, positions["bar"].y) == (2, 1)


def test_graphic_positions_respects_other_bracketed_styles() -> None:
    """Non-graphic bracketed styles stop advancing the x position."""
    content = _content([[("", "ab"), ("[SetCursorPosition]", ""), ("", "cd")]])
    assert content.graphic_positions == {}
