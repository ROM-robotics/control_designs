"""Filesystem paths and lookup helpers for bundled and system assets."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence

SCRIPT_DIRECTORY = Path(__file__).resolve().parents[2]
REPOSITORY_ROOT = SCRIPT_DIRECTORY.parent
APP_ICON_PATH = REPOSITORY_ROOT / "images" / "icon.jpeg"
BUNDLED_MYANMAR_FONT_PATH = (
    SCRIPT_DIRECTORY / "assets" / "fonts" / "NotoSansMyanmar-Variable.ttf"
)

SYMBOL_FONT_REGULAR_CANDIDATES = [
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
]
SYMBOL_FONT_BOLD_CANDIDATES = [
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
]
PADAUK_REGULAR_CANDIDATES = [
    Path("/usr/share/fonts/truetype/padauk/Padauk-Regular.ttf"),
    Path("/usr/share/fonts/truetype/padauk/Padauk.ttf"),
]
PADAUK_BOLD_CANDIDATES = [
    Path("/usr/share/fonts/truetype/padauk/Padauk-Bold.ttf"),
]


def find_first_existing_path(candidate_paths: Sequence[Path]) -> Optional[Path]:
    for candidate_path in candidate_paths:
        if candidate_path.exists():
            return candidate_path
    return None

