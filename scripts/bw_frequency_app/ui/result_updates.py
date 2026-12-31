"""UI state updates when the active tab input or active tab changes."""

from __future__ import annotations

from typing import Dict, List, Tuple

import tkinter as tk

from bw_frequency_app.config.app_content import get_tab_placeholder_result_rows
from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.core.frequency_analysis import (
    build_mcu_table_from_tau_ms,
    build_navigation_table,
    build_ros2_control_table_from_sample_frequency_hz,
    build_uart_table_from_sample_frequency_hz,
)
from bw_frequency_app.core.sample_frequency_input import (
    parse_sample_frequency_hz_input,
)
from bw_frequency_app.core.tau_input import parse_tau_ms_input
from bw_frequency_app.ui.canvas_text import (
    measure_mixed_text_height,
    update_mixed_text_canvas_item,
)
from bw_frequency_app.ui.results_card import (
    get_tone_bar_color,
    get_tone_value_color,
)


def update_status_message(
    canvas_widget: tk.Canvas,
    input_state: Dict[str, object],
    message_text: str,
    is_error: bool,
) -> None:
    status_item_id = input_state.get("status_item_id")
    if status_item_id is None:
        return
    color_hex = (
        COLOR_PROFILE_5["accent_yellow"]
        if is_error
        else COLOR_PROFILE_5["foreground_muted"]
    )
    update_mixed_text_canvas_item(
        canvas_widget,
        int(status_item_id),
        message_text,
        int(input_state["status_font_size"]),
        color_hex,
        max_width_px=float(input_state["status_max_width"]),
        line_height_factor=1.5,
    )


def center_table_row_cell_vertically(
    canvas_widget: tk.Canvas,
    item_id: int,
    text: str,
    x_position: float,
    row_top: float,
    row_height: float,
    font_size: int,
    color_hex: str,
    weight: str,
    max_width: int,
    line_height_factor: float,
) -> None:
    cell_height = measure_mixed_text_height(
        text,
        font_size,
        color_hex,
        weight=weight,
        max_width_px=max_width,
        line_height_factor=line_height_factor,
    )
    y_position = row_top + max(0.0, (row_height - cell_height) / 2.0)
    canvas_widget.coords(item_id, x_position, y_position)


def update_result_table_row(
    canvas_widget: tk.Canvas,
    row_widgets: Dict[str, object],
    row_spec: Dict[str, str],
) -> None:
    tone = row_spec.get("tone", "normal")
    value_color = get_tone_value_color(tone)
    label_text = row_spec["label"]
    value_text = row_spec["value"]
    note_text = row_spec["note"]
    label_size = int(row_widgets["label_size_px"])
    value_size = int(row_widgets["value_size_px"])
    note_size = int(row_widgets["note_size_px"])
    label_width = int(row_widgets["label_width"])
    value_width = int(row_widgets["value_width"])
    note_width = int(row_widgets["note_width"])

    canvas_widget.itemconfigure(
        int(row_widgets["accent_item"]),
        fill=get_tone_bar_color(tone),
    )
    update_mixed_text_canvas_item(
        canvas_widget,
        int(row_widgets["label_item"]),
        label_text,
        label_size,
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
        max_width_px=label_width,
        line_height_factor=1.25,
    )
    update_mixed_text_canvas_item(
        canvas_widget,
        int(row_widgets["value_item"]),
        value_text,
        value_size,
        value_color,
        weight="bold",
        max_width_px=value_width,
        line_height_factor=1.25,
    )
    update_mixed_text_canvas_item(
        canvas_widget,
        int(row_widgets["note_item"]),
        note_text,
        note_size,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=note_width,
        line_height_factor=1.35,
    )
    row_top = float(row_widgets["row_top"])
    row_height = float(row_widgets["row_height"])
    center_table_row_cell_vertically(
        canvas_widget,
        int(row_widgets["label_item"]),
        label_text,
        float(row_widgets["label_x"]),
        row_top,
        row_height,
        label_size,
        COLOR_PROFILE_5["foreground_muted"],
        "bold",
        label_width,
        1.25,
    )
    center_table_row_cell_vertically(
        canvas_widget,
        int(row_widgets["value_item"]),
        value_text,
        float(row_widgets["value_x"]),
        row_top,
        row_height,
        value_size,
        value_color,
        "bold",
        value_width,
        1.25,
    )
    center_table_row_cell_vertically(
        canvas_widget,
        int(row_widgets["note_item"]),
        note_text,
        float(row_widgets["note_x"]),
        row_top,
        row_height,
        note_size,
        COLOR_PROFILE_5["foreground_muted"],
        "regular",
        note_width,
        1.35,
    )


def update_result_table_rows(
    canvas_widget: tk.Canvas,
    result_rows: List[Dict[str, object]],
    row_specs: Tuple[Dict[str, str], ...],
) -> None:
    for row_widgets, row_spec in zip(result_rows, row_specs):
        update_result_table_row(canvas_widget, row_widgets, row_spec)


def reset_result_displays_to_placeholders(
    canvas_widget: tk.Canvas,
    result_rows: List[Dict[str, object]],
    active_tab_index: int,
) -> None:
    placeholder_rows = get_tab_placeholder_result_rows(active_tab_index)
    update_result_table_rows(
        canvas_widget,
        result_rows,
        placeholder_rows,
    )


def build_active_tab_table_rows(
    active_tab_index: int,
    tau_variable: tk.StringVar,
    sample_frequency_variable: tk.StringVar,
) -> Tuple[Tuple[Dict[str, str], ...], str]:
    if active_tab_index == 0:
        tau_ms = parse_tau_ms_input(tau_variable.get())
        return (
            build_mcu_table_from_tau_ms(tau_ms),
            f"τ = {tau_ms:g} ms · တွက်ချက်ပြီးပါပြီ။",
        )
    if active_tab_index == 1:
        sample_frequency_hz = parse_sample_frequency_hz_input(
            sample_frequency_variable.get()
        )
        return (
            build_uart_table_from_sample_frequency_hz(sample_frequency_hz),
            f"f_s = {sample_frequency_hz:g} Hz · တွက်ချက်ပြီးပါပြီ။",
        )
    if active_tab_index == 2:
        sample_frequency_hz = parse_sample_frequency_hz_input(
            sample_frequency_variable.get()
        )
        return (
            build_ros2_control_table_from_sample_frequency_hz(sample_frequency_hz),
            f"f_s = {sample_frequency_hz:g} Hz · တွက်ချက်ပြီးပါပြီ။",
        )
    return (
        build_navigation_table(),
        "Navigation guideline ကို ပြထားပါတယ်။",
    )


def handle_active_tab_input_change(
    canvas_widget: tk.Canvas,
    tau_variable: tk.StringVar,
    sample_frequency_variable: tk.StringVar,
    input_state: Dict[str, object],
    result_rows: List[Dict[str, object]],
    active_tab_index: int,
) -> None:
    """Recalculate table rows and status for the active tab and its input."""
    try:
        table_rows, status_text = build_active_tab_table_rows(
            active_tab_index,
            tau_variable,
            sample_frequency_variable,
        )
    except ValueError as input_error:
        reset_result_displays_to_placeholders(
            canvas_widget,
            result_rows,
            active_tab_index,
        )
        error_message = str(input_error)
        if error_message:
            update_status_message(
                canvas_widget,
                input_state,
                error_message,
                is_error=True,
            )
        else:
            update_status_message(
                canvas_widget,
                input_state,
                str(input_state.get("status_idle_text", "")),
                is_error=False,
            )
        return

    update_result_table_rows(canvas_widget, result_rows, table_rows)
    update_status_message(
        canvas_widget,
        input_state,
        status_text,
        is_error=False,
    )
