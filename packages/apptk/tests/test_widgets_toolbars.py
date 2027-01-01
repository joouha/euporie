"""Tests for toolbar widgets."""

from __future__ import annotations

import weakref

from apptk.application.application import Application
from apptk.application.current import set_app
from apptk.commands import get_cmd
from apptk.input.defaults import create_pipe_input
from apptk.key_binding.key_processor import KeyPressEvent
from apptk.key_binding.vi_state import InputMode
from apptk.layout import Layout, Window
from apptk.layout.controls import DummyControl
from apptk.output import DummyOutput
from apptk.widgets.toolbars import CommandBar


def _make_event(app: Application) -> KeyPressEvent:
    """Create a key press event for the given application."""
    return KeyPressEvent(
        key_processor_ref=weakref.ref(app.key_processor),
        arg=None,
        key_sequence=[],
        previous_key_sequence=[],
        is_repeat=False,
    )


def test_command_bar_activation_without_buffer() -> None:
    """Command bar commands are no-ops when the buffer is not in the layout."""
    with create_pipe_input() as pipe_input:
        app = Application(
            layout=Layout(Window(DummyControl())),
            output=DummyOutput(),
            input=pipe_input,
        )
        with set_app(app):
            event = _make_event(app)
            for name in (
                "activate-command-bar",
                "activate-command-bar-shell",
                "deactivate-command-bar",
            ):
                get_cmd(name).key_handler(event)
            assert isinstance(app.layout.current_control, DummyControl)


def test_command_bar_activation_focuses_buffer() -> None:
    """Command bar activation focuses the command buffer when it is present."""
    bar = CommandBar()
    with create_pipe_input() as pipe_input:
        app = Application(
            layout=Layout(bar.container),
            output=DummyOutput(),
            input=pipe_input,
        )
        with set_app(app):
            get_cmd("activate-command-bar").key_handler(_make_event(app))
            assert app.layout.current_control is bar.control
            assert app.vi_state.input_mode == InputMode.INSERT

            get_cmd("deactivate-command-bar").key_handler(_make_event(app))
            assert app.vi_state.input_mode == InputMode.NAVIGATION


def test_command_bar_shell_activation_sets_prefix() -> None:
    """Shell command bar activation prefills the shell prefix."""
    bar = CommandBar()
    with create_pipe_input() as pipe_input:
        app = Application(
            layout=Layout(bar.container),
            output=DummyOutput(),
            input=pipe_input,
        )
        with set_app(app):
            get_cmd("activate-command-bar-shell").key_handler(_make_event(app))
            assert app.layout.current_control is bar.control
            assert bar.buffer.text == "shell "
            assert app.vi_state.input_mode == InputMode.INSERT
