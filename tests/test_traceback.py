"""Tests for pytest_examples.traceback – specifically Python 3.13+ CodeType compatibility."""
from __future__ import annotations

import sys
from pathlib import Path
from types import FrameType

import pytest

from pytest_examples.find_examples import CodeExample
from pytest_examples.traceback import create_custom_frame


def _get_real_frame() -> FrameType:
    """Return the current stack frame (the caller's frame)."""
    return sys._getframe(0)


class TestCreateCustomFramePython313Branch:
    """Verify that the Python 3.13+ CodeType branch works correctly.

    The 3.13 branch passes all 18 positional arguments to ``CodeType``
    (including ``co_freevars`` and ``co_cellvars``), which is required
    for Python 3.13+ where those parameters are no longer optional.
    """

    def test_create_custom_frame_python_313_branch(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Monkeypatch sys.version_info to (3, 13, 0), call create_custom_frame
        with a real stack frame, and assert it does not raise TypeError and
        returns a frame whose code object filename matches the example path.
        """
        # Force the 3.13 branch regardless of the actual Python version.
        monkeypatch.setattr(sys, 'version_info', (3, 13, 0, 'final', 0))

        example = CodeExample.create(
            source='x = 1\n',
            path=Path('test_example.md'),
            start_line=5,
        )

        frame = _get_real_frame()

        # Must not raise TypeError (the bug on 3.13 when only 16 args are passed).
        new_frame = create_custom_frame(frame, example)

        assert isinstance(new_frame, FrameType)
        assert new_frame.f_code.co_filename == str(example.path)

    def test_create_custom_frame_python_313_co_firstlineno_adjusted(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Verify that co_firstlineno is offset by example.start_line in the 3.13 branch."""
        monkeypatch.setattr(sys, 'version_info', (3, 13, 0, 'final', 0))

        start_line = 10
        example = CodeExample.create(
            source='y = 2\n',
            path=Path('another.md'),
            start_line=start_line,
        )

        frame = _get_real_frame()
        new_frame = create_custom_frame(frame, example)

        expected_firstlineno = frame.f_code.co_firstlineno + start_line
        assert new_frame.f_code.co_firstlineno == expected_firstlineno

    def test_create_custom_frame_python_313_preserves_code_attributes(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Verify that code attributes like co_name and co_qualname are preserved."""
        monkeypatch.setattr(sys, 'version_info', (3, 13, 0, 'final', 0))

        example = CodeExample.create(
            source='z = 3\n',
            path=Path('test.md'),
            start_line=0,
        )

        frame = _get_real_frame()
        new_frame = create_custom_frame(frame, example)

        assert new_frame.f_code.co_name == frame.f_code.co_name
        assert new_frame.f_code.co_qualname == frame.f_code.co_qualname
