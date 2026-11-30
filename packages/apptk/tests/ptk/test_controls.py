"""Tests for layout controls."""

from __future__ import annotations

from typing import TYPE_CHECKING

from apptk.buffer import Buffer
from apptk.document import Document
from apptk.layout.controls import BufferControl, UIContent

if TYPE_CHECKING:
    import pytest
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


def test_preferred_height_uses_line_count_without_wrapping(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Without wrapping the height is the document line count."""
    control = BufferControl(buffer=Buffer(document=Document("a\nb\nc")))

    def _fail(*args: object, **kwargs: object) -> UIContent:
        raise AssertionError("create_content should not be called")

    monkeypatch.setattr(control, "create_content", _fail)
    assert control.preferred_height(80, 24, False, None) == 3


def test_preferred_height_caps_before_rendering(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Tall documents return the available height without rendering."""
    control = BufferControl(
        buffer=Buffer(document=Document("\n".join("line" for _ in range(100))))
    )

    def _fail(*args: object, **kwargs: object) -> UIContent:
        raise AssertionError("create_content should not be called")

    monkeypatch.setattr(control, "create_content", _fail)
    assert control.preferred_height(80, 10, True, None) == 10


def test_preferred_height_measures_short_wrapped_documents(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Short wrapped documents are measured from their rendered content."""
    control = BufferControl(buffer=Buffer(document=Document("abcd\nefgh")))
    called: list[tuple[int, int]] = []

    def _create_content(
        width: int, height: int, preview_search: bool = False
    ) -> UIContent:
        called.append((width, height))
        return _content(
            [
                [("", "abcd")],
                [("", "efgh")],
            ]
        )

    monkeypatch.setattr(control, "create_content", _create_content)
    assert control.preferred_height(4, 10, True, None) == 2
    assert called == [(4, 1)]
