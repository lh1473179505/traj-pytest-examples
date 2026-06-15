from __future__ import annotations

import sys

import pytest

from pytest_examples import CodeExample
from pytest_examples.traceback import create_custom_frame


@pytest.mark.skipif(sys.version_info < (3, 11), reason='Test requires Python 3.11+ CodeType attributes')
def test_create_custom_frame_python_313_branch(monkeypatch):
    """Verify that the 3.13+ CodeType branch works without raising TypeError."""
    monkeypatch.setattr(sys, 'version_info', (3, 13, 0))

    example = CodeExample.create('x = 1\n', start_line=5)
    frame = sys._getframe(0)

    result = create_custom_frame(frame, example)

    assert result.f_code.co_filename == str(example.path)
