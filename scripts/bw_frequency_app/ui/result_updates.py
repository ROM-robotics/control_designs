"""UI state updates when the tau input changes."""

from __future__ import annotations

from typing import Dict, List

import tkinter as tk

from bw_frequency_app.config.app_content import PLACEHOLDER_RESULT_ROWS
from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.core.frequency_analysis import analyze_motor_frequency_from_tau_ms
from bw_frequency_app.core.tau_input import parse_tau_ms_input
from bw_frequency_app.ui.canvas_text import update_mixed_text_canvas_item

def update_status_message(
    canvas_widget: tk.Canvas,
    input_state: Dict[str, object],
    message_text: str,
    is_error: bool,
) -> None:
    color_hex = (
        COLOR_PROFILE_5["accent_yellow"]
        if is_error
        else COLOR_PROFILE_5["foreground_muted"]
    )
    update_mixed_text_canvas_item(
        canvas_widget,
        int(input_state["status_item_id"]),
        message_text,
        int(input_state["status_font_size"]),
        color_hex,
        max_width_px=float(input_state["status_max_width"]),
        line_height_factor=1.5,
    )


def reset_result_displays_to_placeholders(
    canvas_widget: tk.Canvas,
    result_rows: List[Dict[str, object]],
) -> None:
    for row_widgets, row_spec in zip(result_rows, PLACEHOLDER_RESULT_ROWS):
        update_mixed_text_canvas_item(
            canvas_widget,
            int(row_widgets["value_item"]),
            row_spec["value"],
            int(row_widgets["value_size_px"]),
            COLOR_PROFILE_5["foreground"],
            weight="bold",
        )
        update_mixed_text_canvas_item(
            canvas_widget,
            int(row_widgets["detail_item"]),
            row_spec["detail"],
            int(row_widgets["detail_size_px"]),
            COLOR_PROFILE_5["foreground_muted"],
            max_width_px=float(row_widgets["detail_max_width"]),
            line_height_factor=1.45,
        )


def update_result_displays_from_tau(
    canvas_widget: tk.Canvas,
    tau_ms: float,
    result_rows: List[Dict[str, object]],
) -> None:
    analysis = analyze_motor_frequency_from_tau_ms(tau_ms)
    value_texts = analysis.result_values
    detail_texts = analysis.result_details

    for row_widgets, value_text, detail_text in zip(
        result_rows,
        value_texts,
        detail_texts,
    ):
        update_mixed_text_canvas_item(
            canvas_widget,
            int(row_widgets["value_item"]),
            value_text,
            int(row_widgets["value_size_px"]),
            COLOR_PROFILE_5["foreground"],
            weight="bold",
        )
        update_mixed_text_canvas_item(
            canvas_widget,
            int(row_widgets["detail_item"]),
            detail_text,
            int(row_widgets["detail_size_px"]),
            COLOR_PROFILE_5["foreground_muted"],
            max_width_px=float(row_widgets["detail_max_width"]),
            line_height_factor=1.45,
        )


def handle_tau_input_change(
    canvas_widget: tk.Canvas,
    tau_variable: tk.StringVar,
    input_state: Dict[str, object],
    result_rows: List[Dict[str, object]],
) -> None:
    try:
        tau_ms = parse_tau_ms_input(tau_variable.get())
    except ValueError as input_error:
        reset_result_displays_to_placeholders(canvas_widget, result_rows)
        error_message = str(input_error)
        if error_message:
            update_status_message(canvas_widget, input_state, error_message, is_error=True)
        else:
            update_status_message(
                canvas_widget,
                input_state,
                "τ ထည့်ပြီး Frequency များ အလိုအလျောက် တွက်ပေးမည်။",
                is_error=False,
            )
        return

    update_result_displays_from_tau(canvas_widget, tau_ms, result_rows)
    update_status_message(
        canvas_widget,
        input_state,
        f"τ = {tau_ms:g} ms မှ တွက်ချက်ပြီးပါပြီ။",
        is_error=False,
    )
