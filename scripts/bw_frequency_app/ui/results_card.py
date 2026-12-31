"""Results table card showing tab-aware recommendation rows."""

from __future__ import annotations

from typing import Dict, List, Tuple

import tkinter as tk

from bw_frequency_app.config.app_content import (
    RESULT_TABLE_COLUMN_TITLES,
    get_tab_placeholder_result_rows,
)
from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.layout.responsive_layout import (
    scale_control_px,
    scale_font_px,
)
from bw_frequency_app.ui.canvas_text import (
    measure_mixed_text_height,
    place_mixed_text_on_canvas,
    place_rounded_panel_on_canvas,
)

TAB_CONTENT_TAGS = ("tab_content", "results_card")


def get_tone_bar_color(tone: str) -> str:
    if tone == "highlight":
        return COLOR_PROFILE_5["accent_yellow"]
    if tone == "warning":
        return COLOR_PROFILE_5["button_primary"]
    return COLOR_PROFILE_5["foreground_muted"]


def get_tone_value_color(tone: str) -> str:
    if tone == "highlight":
        return COLOR_PROFILE_5["accent_yellow"]
    if tone == "warning":
        return COLOR_PROFILE_5["button_primary"]
    return COLOR_PROFILE_5["foreground"]


def place_results_card_text(
    canvas_widget: tk.Canvas,
    text: str,
    x_position: float,
    y_position: float,
    size_px: int,
    color_hex: str,
    **kwargs,
) -> int:
    return place_mixed_text_on_canvas(
        canvas_widget,
        text,
        x_position,
        y_position,
        size_px,
        color_hex,
        item_tags=TAB_CONTENT_TAGS,
        **kwargs,
    )


def compute_table_column_geometry(
    table_left: int,
    table_right: int,
    font_scale: float,
) -> Dict[str, object]:
    text_left = table_left + scale_control_px(24, font_scale)
    text_right = table_right - scale_control_px(14, font_scale)
    column_gap = scale_control_px(12, font_scale)
    usable_width = max(1, text_right - text_left - 2 * column_gap)
    label_width = int(round(usable_width * 0.32))
    value_width = int(round(usable_width * 0.29))
    note_width = max(
        1,
        usable_width - label_width - value_width,
    )
    value_x = text_left + label_width + column_gap
    note_x = value_x + value_width + column_gap
    return {
        "label_x": text_left,
        "value_x": value_x,
        "note_x": note_x,
        "label_width": label_width,
        "value_width": value_width,
        "note_width": note_width,
    }


def place_centered_table_cell(
    canvas_widget: tk.Canvas,
    text: str,
    x_position: float,
    row_top: float,
    row_height: float,
    max_width: int,
    font_size: int,
    color_hex: str,
    weight: str,
    line_height_factor: float,
) -> int:
    cell_height = measure_mixed_text_height(
        text,
        font_size,
        color_hex,
        weight=weight,
        max_width_px=max_width,
        line_height_factor=line_height_factor,
    )
    y_position = row_top + max(0.0, (row_height - cell_height) / 2.0)
    return place_results_card_text(
        canvas_widget,
        text,
        x_position,
        y_position,
        font_size,
        color_hex,
        weight=weight,
        max_width_px=max_width,
        line_height_factor=line_height_factor,
    )


def draw_results_table_frame(
    canvas_widget: tk.Canvas,
    table_bounds: Tuple[int, int, int, int],
    header_height: int,
    font_scale: float,
    column_geometry: Dict[str, object],
) -> None:
    table_left, table_top, table_right, table_bottom = table_bounds
    place_rounded_panel_on_canvas(
        canvas_widget,
        table_left,
        table_top,
        max(2, table_right - table_left),
        max(2, table_bottom - table_top),
        scale_control_px(12, font_scale),
        COLOR_PROFILE_5["surface_deep"],
        COLOR_PROFILE_5["surface_alt"],
        max(1, scale_control_px(1, font_scale)),
        item_tags=TAB_CONTENT_TAGS,
    )
    place_rounded_panel_on_canvas(
        canvas_widget,
        table_left + 1,
        table_top + 1,
        max(2, table_right - table_left - 2),
        max(2, header_height - 2),
        scale_control_px(10, font_scale),
        COLOR_PROFILE_5["table_header"],
        None,
        item_tags=TAB_CONTENT_TAGS,
    )
    header_font_size = scale_font_px(10, font_scale)
    column_x_positions = (
        column_geometry["label_x"],
        column_geometry["value_x"],
        column_geometry["note_x"],
    )
    column_widths = (
        column_geometry["label_width"],
        column_geometry["value_width"],
        column_geometry["note_width"],
    )
    for title_text, x_position, max_width in zip(
        RESULT_TABLE_COLUMN_TITLES,
        column_x_positions,
        column_widths,
    ):
        header_text_height = measure_mixed_text_height(
            title_text,
            header_font_size,
            COLOR_PROFILE_5["foreground"],
            weight="bold",
        )
        place_results_card_text(
            canvas_widget,
            title_text,
            x_position,
            table_top + max(0.0, (header_height - header_text_height) / 2.0),
            header_font_size,
            COLOR_PROFILE_5["foreground"],
            weight="bold",
            max_width_px=max_width,
        )


def create_result_table_row_on_canvas(
    canvas_widget: tk.Canvas,
    row_bounds: Tuple[int, int, int, int],
    table_left: int,
    row_spec: Dict[str, str],
    column_geometry: Dict[str, object],
    font_scale: float,
) -> Dict[str, object]:
    row_left, row_top, row_right, row_bottom = row_bounds
    row_height = row_bottom - row_top
    label_font_size = scale_font_px(11, font_scale)
    value_font_size = scale_font_px(15, font_scale)
    note_font_size = scale_font_px(10, font_scale)

    accent_bar_item = canvas_widget.create_rectangle(
        table_left + scale_control_px(9, font_scale),
        row_top + scale_control_px(6, font_scale),
        table_left + scale_control_px(12, font_scale),
        row_bottom - scale_control_px(6, font_scale),
        fill=get_tone_bar_color(row_spec.get("tone", "normal")),
        outline="",
        tags=TAB_CONTENT_TAGS + ("table_row_accent",),
    )
    tone = row_spec.get("tone", "normal")
    label_item = place_centered_table_cell(
        canvas_widget,
        row_spec["label"],
        float(column_geometry["label_x"]),
        float(row_top),
        float(row_height),
        int(column_geometry["label_width"]),
        label_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        "bold",
        1.25,
    )
    value_item = place_centered_table_cell(
        canvas_widget,
        row_spec["value"],
        float(column_geometry["value_x"]),
        float(row_top),
        float(row_height),
        int(column_geometry["value_width"]),
        value_font_size,
        get_tone_value_color(tone),
        "bold",
        1.25,
    )
    note_item = place_centered_table_cell(
        canvas_widget,
        row_spec["note"],
        float(column_geometry["note_x"]),
        float(row_top),
        float(row_height),
        int(column_geometry["note_width"]),
        note_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        "regular",
        1.35,
    )
    return {
        "accent_item": accent_bar_item,
        "label_item": label_item,
        "value_item": value_item,
        "note_item": note_item,
        "label_x": float(column_geometry["label_x"]),
        "value_x": float(column_geometry["value_x"]),
        "note_x": float(column_geometry["note_x"]),
        "label_width": int(column_geometry["label_width"]),
        "value_width": int(column_geometry["value_width"]),
        "note_width": int(column_geometry["note_width"]),
        "label_size_px": label_font_size,
        "value_size_px": value_font_size,
        "note_size_px": note_font_size,
        "row_top": float(row_top),
        "row_height": float(row_height),
        "table_left": float(table_left),
        "row_bottom": float(row_bottom),
    }


def build_results_card_content(
    canvas_widget: tk.Canvas,
    layout: Dict[str, object],
    active_tab_index: int = 0,
) -> List[Dict[str, object]]:
    """Build the results header and recommendation table for the active tab."""
    font_scale = float(layout["font_scale"])
    card_left, card_top, card_right, _card_bottom = layout["results_card_bounds"]
    padding_x = scale_control_px(24, font_scale)
    content_left = card_left + padding_x
    content_right = card_right - padding_x

    place_results_card_text(
        canvas_widget,
        "RESULTS",
        content_left,
        card_top + scale_control_px(20, font_scale),
        scale_font_px(11, font_scale),
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
    )
    place_results_card_text(
        canvas_widget,
        "Input ပြောင်းလျှင် အလိုအလျောက် update ဖြစ်မည်",
        content_right,
        card_top + scale_control_px(18, font_scale),
        scale_font_px(12, font_scale),
        COLOR_PROFILE_5["foreground_muted"],
        anchor="ne",
    )

    table_left, table_top, table_right, table_bottom = layout[
        "results_table_bounds"
    ]
    placeholder_rows = get_tab_placeholder_result_rows(active_tab_index)
    header_height = scale_control_px(30, font_scale)
    column_geometry = compute_table_column_geometry(
        table_left,
        table_right,
        font_scale,
    )
    draw_results_table_frame(
        canvas_widget,
        (table_left, table_top, table_right, table_bottom),
        header_height,
        font_scale,
        column_geometry,
    )

    rows_top = table_top + header_height
    rows_bottom = table_bottom - scale_control_px(4, font_scale)
    row_count = max(1, len(placeholder_rows))
    row_height = (rows_bottom - rows_top) / row_count
    for boundary_index in range(1, row_count):
        boundary_y = rows_top + boundary_index * row_height
        canvas_widget.create_line(
            table_left + scale_control_px(14, font_scale),
            boundary_y,
            table_right - scale_control_px(14, font_scale),
            boundary_y,
            fill=COLOR_PROFILE_5["surface_alt"],
            width=1,
            tags=TAB_CONTENT_TAGS + ("table_row_separator",),
        )

    rows: List[Dict[str, object]] = []
    for row_index, row_spec in enumerate(placeholder_rows):
        row_top = rows_top + row_index * row_height
        row_bottom = rows_top + (row_index + 1) * row_height
        rows.append(
            create_result_table_row_on_canvas(
                canvas_widget,
                (table_left, int(round(row_top)), table_right, int(round(row_bottom))),
                table_left,
                row_spec,
                column_geometry,
                font_scale,
            )
        )
    return rows
