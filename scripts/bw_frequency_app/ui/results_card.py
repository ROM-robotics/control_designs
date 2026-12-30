"""Results card rows showing frequency values, details and formulas."""

from __future__ import annotations

from typing import Dict, List, Tuple

import tkinter as tk

from bw_frequency_app.config.app_content import PLACEHOLDER_RESULT_ROWS
from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.layout.responsive_layout import (
    scale_control_px,
    scale_font_px,
)
from bw_frequency_app.ui.canvas_text import (
    measure_mixed_text_height,
    place_latex_equation_on_canvas,
    place_mixed_text_on_canvas,
    place_rounded_panel_on_canvas,
)

def create_result_row_on_canvas(
    canvas_widget: tk.Canvas,
    row_bounds: Tuple[int, int, int, int],
    row_spec: Dict[str, str],
    layout: Dict[str, object],
) -> Dict[str, object]:
    font_scale = float(layout["font_scale"])
    row_left, row_top, row_right, row_bottom = row_bounds
    row_width = row_right - row_left
    row_height = row_bottom - row_top

    place_rounded_panel_on_canvas(
        canvas_widget,
        row_left + scale_control_px(10, font_scale),
        row_top + scale_control_px(14, font_scale),
        max(2, scale_control_px(4, font_scale)),
        row_height - scale_control_px(28, font_scale),
        max(1, scale_control_px(2, font_scale)),
        COLOR_PROFILE_5[row_spec["accent"]],
        None,
    )

    text_left = row_left + scale_control_px(28, font_scale)
    title_font_size = scale_font_px(11, font_scale)
    value_font_size = scale_font_px(25, font_scale)
    detail_font_size = scale_font_px(12, font_scale)
    formula_max_width = scale_control_px(208, font_scale)
    detail_max_width = max(
        scale_control_px(100, font_scale),
        row_width
        - scale_control_px(28 + 20 + 30, font_scale)
        - formula_max_width,
    )

    title_height = measure_mixed_text_height(
        row_spec["title"],
        title_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
    )
    value_height = measure_mixed_text_height(
        row_spec["value"],
        value_font_size,
        COLOR_PROFILE_5["foreground"],
        weight="bold",
    )
    detail_height = measure_mixed_text_height(
        row_spec["detail"],
        detail_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=detail_max_width,
        line_height_factor=1.45,
    )
    title_value_gap = scale_control_px(4, font_scale)
    value_detail_gap = scale_control_px(8, font_scale)
    text_block_height = (
        title_height + title_value_gap + value_height + value_detail_gap + detail_height
    )
    block_top = row_top + max(0, (row_height - text_block_height) // 2)

    title_item = place_mixed_text_on_canvas(
        canvas_widget,
        row_spec["title"],
        text_left,
        block_top,
        title_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
    )
    value_top = block_top + title_height + title_value_gap
    value_item = place_mixed_text_on_canvas(
        canvas_widget,
        row_spec["value"],
        text_left,
        value_top,
        value_font_size,
        COLOR_PROFILE_5["foreground"],
        weight="bold",
    )
    detail_top = value_top + value_height + value_detail_gap
    detail_item = place_mixed_text_on_canvas(
        canvas_widget,
        row_spec["detail"],
        text_left,
        detail_top,
        detail_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=detail_max_width,
        line_height_factor=1.45,
    )
    formula_item = place_latex_equation_on_canvas(
        canvas_widget,
        row_spec["formula"],
        row_right - scale_control_px(20, font_scale),
        row_top + row_height / 2.0,
        scale_control_px(38, font_scale),
        COLOR_PROFILE_5["foreground"],
        max_width_px=formula_max_width,
        anchor="e",
    )
    return {
        "title_item": title_item,
        "value_item": value_item,
        "detail_item": detail_item,
        "formula_item": formula_item,
        "value_size_px": value_font_size,
        "detail_size_px": detail_font_size,
        "detail_max_width": detail_max_width,
    }


def build_results_card_content(
    canvas_widget: tk.Canvas,
    layout: Dict[str, object],
) -> List[Dict[str, object]]:
    font_scale = float(layout["font_scale"])
    card_left, card_top, card_right, _card_bottom = layout["results_card_bounds"]
    padding_x = scale_control_px(24, font_scale)
    content_left = card_left + padding_x
    content_right = card_right - padding_x

    place_mixed_text_on_canvas(
        canvas_widget,
        "RESULTS",
        content_left,
        card_top + scale_control_px(20, font_scale),
        scale_font_px(11, font_scale),
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
    )
    place_mixed_text_on_canvas(
        canvas_widget,
        "τ ပြောင်းလျှင် အလိုအလျောက် update ဖြစ်မည်",
        content_right,
        card_top + scale_control_px(18, font_scale),
        scale_font_px(13, font_scale),
        COLOR_PROFILE_5["foreground_muted"],
        anchor="ne",
    )

    rows: List[Dict[str, object]] = []
    for row_index, row_spec in enumerate(PLACEHOLDER_RESULT_ROWS):
        row_bounds = layout["result_row_bounds"][row_index]
        rows.append(
            create_result_row_on_canvas(
                canvas_widget,
                row_bounds,
                row_spec,
                layout,
            )
        )
    return rows
