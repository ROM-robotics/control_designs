"""Color conversion and blending helpers."""

from __future__ import annotations

from typing import Tuple

def hex_color_to_rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    cleaned_hex = hex_color.lstrip("#")
    red, green, blue = (
        int(cleaned_hex[index : index + 2], 16) for index in (0, 2, 4)
    )
    return (red, green, blue, alpha)


def blend_two_rgb_colors(
    start_rgb: Tuple[int, int, int],
    end_rgb: Tuple[int, int, int],
    ratio: float,
) -> Tuple[int, int, int]:
    clamped_ratio = max(0.0, min(1.0, ratio))
    return tuple(
        int(round(start + (end - start) * clamped_ratio))
        for start, end in zip(start_rgb, end_rgb)
    )


