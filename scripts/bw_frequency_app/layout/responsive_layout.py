"""Responsive layout calculations shared by main window and dialogs."""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

from bw_frequency_app.config.app_content import (
    PIPELINE_TAB_SPECS,
    PLACEHOLDER_RESULT_ROWS,
)
from bw_frequency_app.config.layout_constants import (
    BASE_WINDOW_HEIGHT,
    BASE_WINDOW_WIDTH,
    PIPELINE_TAB_GAP,
    PIPELINE_TAB_HEIGHT,
    PIPELINE_TAB_WIDTH,
)

def scale_layout_px(base_px: float, scale: float) -> int:
    return max(8, int(round(base_px * scale)))


def compute_font_scale(layout_scale: float) -> float:
    return math.sqrt(max(0.4, layout_scale))


def scale_font_px(base_px: float, font_scale: float) -> int:
    return max(8, int(round(base_px * font_scale)))


def scale_control_px(base_px: float, font_scale: float) -> int:
    return max(1, int(round(base_px * font_scale)))


def compute_result_row_bounds(
    results_card_bounds: Tuple[int, int, int, int],
    scale: float,
) -> List[Tuple[int, int, int, int]]:
    card_left, card_top, card_right, _card_bottom = results_card_bounds
    padding_x = scale_layout_px(24, scale)
    content_left = card_left + padding_x
    content_right = card_right - padding_x
    row_top_start = card_top + scale_layout_px(50, scale)
    row_height = scale_layout_px(112, scale)
    row_gap = scale_layout_px(9, scale)
    row_bounds: List[Tuple[int, int, int, int]] = []
    for row_index in range(len(PLACEHOLDER_RESULT_ROWS)):
        row_top = row_top_start + row_index * (row_height + row_gap)
        row_bounds.append((content_left, row_top, content_right, row_top + row_height))
    return row_bounds


def compute_main_layout(canvas_width: int, canvas_height: int) -> Dict[str, object]:
    width = max(1, int(canvas_width))
    height = max(1, int(canvas_height))
    scale = min(width / BASE_WINDOW_WIDTH, height / BASE_WINDOW_HEIGHT)
    scale = max(0.4, scale)
    font_scale = compute_font_scale(scale)
    vertical_offset = max(0.0, (height - BASE_WINDOW_HEIGHT * scale) / 2.0)

    def place_y(base_y: float) -> int:
        return int(round(vertical_offset + base_y * scale))

    edge_margin_x = int(round(60 * scale))
    glass_bounds = (
        edge_margin_x,
        place_y(184),
        width - edge_margin_x,
        int(round(height - vertical_offset - 66 * scale)),
    )

    card_top = place_y(244)
    card_bottom = int(round(height - vertical_offset - 90 * scale))
    input_left = glass_bounds[0] + int(round(32 * scale))
    input_right = input_left + int(round(372 * scale))
    results_left = input_right + int(round(24 * scale))
    results_right = glass_bounds[2] - int(round(32 * scale))
    input_card_bounds = (input_left, card_top, input_right, card_bottom)
    results_card_bounds = (results_left, card_top, results_right, card_bottom)

    tab_width = scale_layout_px(PIPELINE_TAB_WIDTH, scale)
    tab_height = scale_control_px(PIPELINE_TAB_HEIGHT, font_scale)
    tab_gap = scale_layout_px(PIPELINE_TAB_GAP, scale)
    total_tabs_width = (
        len(PIPELINE_TAB_SPECS) * tab_width
        + (len(PIPELINE_TAB_SPECS) - 1) * tab_gap
    )
    tab_start_x = (width - total_tabs_width) / 2.0

    return {
        "width": width,
        "height": height,
        "scale": scale,
        "font_scale": font_scale,
        "vertical_offset": vertical_offset,
        "glass_bounds": glass_bounds,
        "input_card_bounds": input_card_bounds,
        "results_card_bounds": results_card_bounds,
        "result_row_bounds": compute_result_row_bounds(results_card_bounds, scale),
        "glass_radius": scale_layout_px(28, scale),
        "card_radius": scale_layout_px(18, scale),
        "row_radius": scale_layout_px(14, scale),
        "header_title_x": glass_bounds[0] + int(round(4 * scale)),
        "header_title_y": place_y(28),
        "header_subtitle_y": place_y(68),
        "footer_y": int(round(height - vertical_offset - 38 * scale)),
        "tab_width": tab_width,
        "tab_height": tab_height,
        "tab_gap": tab_gap,
        "tab_y": glass_bounds[1] - tab_height + scale_control_px(2, font_scale),
        "tab_start_x": tab_start_x,
        "tab_description_y": place_y(214),
    }
