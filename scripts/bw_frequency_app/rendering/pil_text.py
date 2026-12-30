"""Pillow-based mixed Myanmar/Latin text shaping and rendering."""

from __future__ import annotations

import math
from functools import lru_cache
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from bw_frequency_app.rendering.asset_paths import (
    BUNDLED_MYANMAR_FONT_PATH,
    PADAUK_BOLD_CANDIDATES,
    PADAUK_REGULAR_CANDIDATES,
    SYMBOL_FONT_BOLD_CANDIDATES,
    SYMBOL_FONT_REGULAR_CANDIDATES,
    find_first_existing_path,
)
from bw_frequency_app.rendering.color_utils import hex_color_to_rgba

@lru_cache(maxsize=64)
def load_primary_myanmar_font(size_px: int, weight: str) -> ImageFont.FreeTypeFont:
    bundled_path = BUNDLED_MYANMAR_FONT_PATH
    if bundled_path.exists():
        font = ImageFont.truetype(
            str(bundled_path),
            size_px,
            layout_engine=ImageFont.Layout.RAQM,
        )
        try:
            font.set_variation_by_axes([700 if weight == "bold" else 400, 100])
        except (OSError, ValueError):
            pass
        return font

    font_path = find_first_existing_path(
        PADAUK_BOLD_CANDIDATES if weight == "bold" else PADAUK_REGULAR_CANDIDATES
    )
    if font_path is None:
        font_path = find_first_existing_path(PADAUK_REGULAR_CANDIDATES)
    if font_path is None:
        return ImageFont.load_default()
    return ImageFont.truetype(
        str(font_path),
        size_px,
        layout_engine=ImageFont.Layout.RAQM,
    )


@lru_cache(maxsize=64)
def load_symbol_fallback_font(size_px: int, weight: str) -> ImageFont.FreeTypeFont:
    font_path = find_first_existing_path(
        SYMBOL_FONT_BOLD_CANDIDATES if weight == "bold" else SYMBOL_FONT_REGULAR_CANDIDATES
    )
    if font_path is None:
        return load_primary_myanmar_font(size_px, weight)
    return ImageFont.truetype(str(font_path), size_px)


def is_myanmar_font_character(character: str) -> bool:
    codepoint = ord(character)
    if 0x1000 <= codepoint <= 0x109F:
        return True
    if 0xAA60 <= codepoint <= 0xAA7F:
        return True
    if 0xA9E0 <= codepoint <= 0xA9FF:
        return True
    if 0x200B <= codepoint <= 0x200D:
        return True
    return False


@lru_cache(maxsize=1024)
def split_text_into_font_runs(text: str) -> List[Tuple[str, bool]]:
    runs: List[Tuple[str, bool]] = []
    current_run = ""
    current_is_myanmar = True
    for character in text:
        character_is_myanmar = is_myanmar_font_character(character)
        if current_run and character_is_myanmar != current_is_myanmar:
            runs.append((current_run, current_is_myanmar))
            current_run = character
        else:
            current_run += character
        current_is_myanmar = character_is_myanmar
    if current_run:
        runs.append((current_run, current_is_myanmar))
    return runs


def get_pil_font_for_text_run(
    is_myanmar_text: bool,
    size_px: int,
    weight: str,
) -> ImageFont.FreeTypeFont:
    if is_myanmar_text:
        return load_primary_myanmar_font(size_px, weight)
    return load_symbol_fallback_font(size_px, weight)


_MEASUREMENT_DRAWER = ImageDraw.Draw(Image.new("RGBA", (1, 1)))


@lru_cache(maxsize=8192)
def measure_mixed_text_width(text: str, size_px: int, weight: str) -> float:
    total_width = 0.0
    for run_text, is_myanmar in split_text_into_font_runs(text):
        font = get_pil_font_for_text_run(is_myanmar, size_px, weight)
        total_width += _MEASUREMENT_DRAWER.textlength(run_text, font=font)
    return total_width


def draw_mixed_text_on_drawer(
    drawer: ImageDraw.ImageDraw,
    x_position: float,
    baseline_y: float,
    text: str,
    size_px: int,
    weight: str,
    fill_color: Tuple[int, int, int, int],
) -> float:
    pen_x = x_position
    for run_text, is_myanmar in split_text_into_font_runs(text):
        font = get_pil_font_for_text_run(is_myanmar, size_px, weight)
        drawer.text(
            (pen_x, baseline_y),
            run_text,
            font=font,
            fill=fill_color,
            anchor="ls",
        )
        pen_x += drawer.textlength(run_text, font=font)
    return pen_x


def wrap_text_to_max_width_px(
    text: str,
    size_px: int,
    weight: str,
    max_width_px: Optional[float],
) -> List[str]:
    if max_width_px is None:
        return text.split("\n")

    wrapped_lines: List[str] = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            wrapped_lines.append("")
            continue
        words = paragraph.split(" ")
        current_line = ""
        for word in words:
            candidate_line = word if not current_line else f"{current_line} {word}"
            if measure_mixed_text_width(candidate_line, size_px, weight) <= max_width_px:
                current_line = candidate_line
                continue
            if current_line:
                wrapped_lines.append(current_line)
                current_line = ""
            if measure_mixed_text_width(word, size_px, weight) <= max_width_px:
                current_line = word
                continue
            piece = ""
            for character in word:
                test_piece = piece + character
                if piece and measure_mixed_text_width(test_piece, size_px, weight) > max_width_px:
                    wrapped_lines.append(piece)
                    piece = character
                else:
                    piece = test_piece
            current_line = piece
        if current_line:
            wrapped_lines.append(current_line)
    return wrapped_lines or [""]


@lru_cache(maxsize=2048)
def get_mixed_line_vertical_metrics(
    line_text: str,
    size_px: int,
    weight: str,
) -> Tuple[int, int]:
    ascent = 0
    descent = 0
    for _run_text, is_myanmar in split_text_into_font_runs(line_text):
        font = get_pil_font_for_text_run(is_myanmar, size_px, weight)
        run_ascent, run_descent = font.getmetrics()
        ascent = max(ascent, run_ascent)
        descent = max(descent, run_descent)
    if ascent == 0:
        fallback_ascent, fallback_descent = load_symbol_fallback_font(size_px, weight).getmetrics()
        return fallback_ascent, fallback_descent
    return ascent, descent


def render_mixed_text_image(
    text: str,
    size_px: int,
    color_hex: str,
    weight: str = "regular",
    max_width_px: Optional[float] = None,
    align: str = "left",
    line_height_factor: float = 1.5,
) -> Image.Image:
    if not text:
        return Image.new("RGBA", (1, 1), (0, 0, 0, 0))

    lines = wrap_text_to_max_width_px(text, size_px, weight, max_width_px)
    line_widths = [measure_mixed_text_width(line, size_px, weight) for line in lines]
    line_metrics: List[Tuple[int, int, int]] = []
    for line_text in lines:
        ascent, descent = get_mixed_line_vertical_metrics(line_text, size_px, weight)
        line_height_px = max(
            int(round(size_px * line_height_factor)),
            ascent + descent + 2,
        )
        line_metrics.append((ascent, descent, line_height_px))

    image_width = max(1, int(math.ceil(max(line_widths, default=1.0))))
    image_height = max(1, sum(metric[2] for metric in line_metrics))
    text_image = Image.new("RGBA", (image_width, image_height), (0, 0, 0, 0))
    drawer = ImageDraw.Draw(text_image)
    fill_color = hex_color_to_rgba(color_hex)

    cursor_y = 0
    for line_text, line_width, (ascent, descent, line_height_px) in zip(
        lines,
        line_widths,
        line_metrics,
    ):
        if align == "center":
            x_position = (image_width - line_width) / 2.0
        elif align == "right":
            x_position = image_width - line_width
        else:
            x_position = 0.0
        baseline_y = (
            cursor_y
            + (line_height_px - (ascent + descent)) / 2.0
            + ascent
        )
        draw_mixed_text_on_drawer(
            drawer,
            x_position,
            baseline_y,
            line_text,
            size_px,
            weight,
            fill_color,
        )
        cursor_y += line_height_px
    return text_image

