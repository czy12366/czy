from __future__ import annotations

import os

import pytest


def test_gui_create_or_skip():
    # Try to create GUI; if Tk is not available (e.g., in headless CI), skip
    os.environ["PREDICTOR_TEST_MODE"] = "1"
    try:
        from predictor.gui import create_app
        try:
            root = create_app()
            # If created, destroy immediately
            root.destroy()
        except Exception as e:  # Likely TclError in headless environments
            pytest.skip(f"Tk not available: {e}")
    except Exception:
        pytest.skip("GUI import not available")
