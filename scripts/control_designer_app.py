"""Launch the ROM Dynamics control-design researcher UI."""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from bw_frequency_app.ui.main_window import build_and_run_main_window


if __name__ == "__main__":
    build_and_run_main_window()
