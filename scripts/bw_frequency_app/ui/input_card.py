"""Input card with the motor time constant entry and action buttons."""

from __future__ import annotations

from typing import Callable, Dict, Optional

import tkinter as tk

from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.layout.responsive_layout import (
    scale_control_px,
    scale_font_px,
)
from bw_frequency_app.ui.canvas_buttons import create_canvas_button
from bw_frequency_app.ui.canvas_text import (
    get_rounded_panel_photo,
    measure_mixed_text_height,
    place_mixed_text_on_canvas,
)

def create_borderless_tau_entry(
    canvas_widget: tk.Canvas,
    tau_variable: tk.StringVar,
    x_position: int,
    y_position: int,
    width: int,
    height: int,
    font_size_px: int,
    background_hex: str,
    foreground_hex: str,
    insert_hex: str,
) -> tk.Entry:
    entry_widget = tk.Entry(
        canvas_widget,
        textvariable=tau_variable,
        font=("DejaVu Sans", font_size_px, "bold"),
        bg=background_hex,
        fg=foreground_hex,
        insertbackground=insert_hex,
        relief="flat",
        bd=0,
        highlightthickness=0,
        justify="left",
    )
    canvas_widget.create_window(
        x_position,
        y_position,
        window=entry_widget,
        anchor="w",
        width=width,
        height=height,
    )
    return entry_widget


def build_input_card_content(
    canvas_widget: tk.Canvas,
    layout: Dict[str, object],
    tau_variable: tk.StringVar,
    on_calculate_requested: Callable[[], None],
    on_checklist_requested: Callable[[], None],
) -> Dict[str, object]:
    font_scale = float(layout["font_scale"])
    card_left, card_top, card_right, card_bottom = layout["input_card_bounds"]
    padding_x = scale_control_px(26, font_scale)
    content_left = card_left + padding_x
    content_width = card_right - card_left - 2 * padding_x

    label_font_size = scale_font_px(11, font_scale)
    heading_font_size = scale_font_px(24, font_scale)
    description_font_size = scale_font_px(13, font_scale)
    example_font_size = scale_font_px(12, font_scale)
    status_font_size = scale_font_px(13, font_scale)

    description_text = "First-order plant အတွက် τ (ms) ကို ထည့်ပါ။"
    status_text = "τ ထည့်ပြီး Frequency များ အလိုအလျောက် တွက်ပေးမည်။"
    input_box_height = scale_control_px(54, font_scale)
    calculate_button_height = scale_control_px(48, font_scale)
    checklist_button_height = scale_control_px(44, font_scale)

    item_heights = [
        measure_mixed_text_height(
            "INPUT",
            label_font_size,
            COLOR_PROFILE_5["foreground_muted"],
            weight="bold",
        ),
        measure_mixed_text_height(
            "Motor Time Constant  τ",
            heading_font_size,
            COLOR_PROFILE_5["foreground"],
            weight="bold",
        ),
        measure_mixed_text_height(
            description_text,
            description_font_size,
            COLOR_PROFILE_5["foreground_muted"],
            max_width_px=content_width,
            line_height_factor=1.55,
        ),
        input_box_height,
        measure_mixed_text_height(
            "ဥပမာ — τ = 50 ms",
            example_font_size,
            COLOR_PROFILE_5["foreground_muted"],
        ),
        calculate_button_height,
        checklist_button_height,
        measure_mixed_text_height(
            status_text,
            status_font_size,
            COLOR_PROFILE_5["foreground_muted"],
            max_width_px=content_width,
            line_height_factor=1.5,
        ),
    ]
    base_gaps = [10, 14, 22, 10, 14, 10, 18]
    gaps = [scale_control_px(gap, font_scale) for gap in base_gaps]
    top_padding = scale_control_px(20, font_scale)
    bottom_padding = scale_control_px(20, font_scale)
    available_height = card_bottom - card_top - top_padding - bottom_padding
    leftover_height = available_height - sum(item_heights) - sum(gaps)
    extra_gap = max(0, leftover_height // len(gaps))
    cursor_y = card_top + top_padding

    place_mixed_text_on_canvas(
        canvas_widget,
        "INPUT",
        content_left,
        cursor_y,
        label_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
    )
    cursor_y += item_heights[0] + gaps[0] + extra_gap

    place_mixed_text_on_canvas(
        canvas_widget,
        "Motor Time Constant  τ",
        content_left,
        cursor_y,
        heading_font_size,
        COLOR_PROFILE_5["foreground"],
        weight="bold",
    )
    cursor_y += item_heights[1] + gaps[1] + extra_gap

    place_mixed_text_on_canvas(
        canvas_widget,
        description_text,
        content_left,
        cursor_y,
        description_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=content_width,
        line_height_factor=1.55,
    )
    cursor_y += item_heights[2] + gaps[2] + extra_gap

    input_box_x = content_left
    input_box_y = cursor_y
    input_box_width = content_width
    input_box_radius = scale_control_px(12, font_scale)
    input_box_fill = COLOR_PROFILE_5["background"]
    normal_outline_photo = get_rounded_panel_photo(
        input_box_width,
        input_box_height,
        input_box_radius,
        input_box_fill,
        COLOR_PROFILE_5["surface_alt"],
    )
    focus_outline_photo = get_rounded_panel_photo(
        input_box_width,
        input_box_height,
        input_box_radius,
        input_box_fill,
        COLOR_PROFILE_5["accent_yellow"],
        max(1, scale_control_px(2, font_scale)),
    )
    input_box_item = canvas_widget.create_image(
        input_box_x,
        input_box_y,
        image=normal_outline_photo,
        anchor="nw",
        tags=("tau_input_area",),
    )

    box_center_y = input_box_y + input_box_height / 2.0
    place_mixed_text_on_canvas(
        canvas_widget,
        "τ =",
        input_box_x + scale_control_px(18, font_scale),
        box_center_y,
        scale_font_px(21, font_scale),
        COLOR_PROFILE_5["accent_yellow"],
        weight="bold",
        anchor="w",
        item_tags=("tau_input_area",),
    )
    entry_left = input_box_x + scale_control_px(66, font_scale)
    entry_width = max(
        scale_control_px(60, font_scale),
        input_box_width
        - scale_control_px(66, font_scale)
        - scale_control_px(62, font_scale),
    )
    entry_height = max(
        scale_control_px(26, font_scale),
        input_box_height - scale_control_px(12, font_scale),
    )
    tau_entry = create_borderless_tau_entry(
        canvas_widget,
        tau_variable,
        entry_left,
        box_center_y,
        entry_width,
        entry_height,
        scale_font_px(17, font_scale),
        input_box_fill,
        COLOR_PROFILE_5["foreground"],
        COLOR_PROFILE_5["accent_yellow"],
    )
    place_mixed_text_on_canvas(
        canvas_widget,
        "ms",
        input_box_x + input_box_width - scale_control_px(20, font_scale),
        box_center_y,
        scale_font_px(15, font_scale),
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
        anchor="e",
        item_tags=("tau_input_area",),
    )

    def focus_tau_entry(_event: Optional[tk.Event] = None) -> str:
        tau_entry.focus_force()
        tau_entry.icursor("end")
        return "break"

    canvas_widget.tag_bind(
        "tau_input_area",
        "<Button-1>",
        focus_tau_entry,
    )
    tau_entry.bind("<Button-1>", lambda _event: tau_entry.focus_set())
    tau_entry.configure(takefocus=True, cursor="xterm")

    def handle_entry_focus_in(_event: tk.Event) -> None:
        canvas_widget.itemconfigure(input_box_item, image=focus_outline_photo)

    def handle_entry_focus_out(_event: tk.Event) -> None:
        canvas_widget.itemconfigure(input_box_item, image=normal_outline_photo)

    tau_entry.bind("<FocusIn>", handle_entry_focus_in)
    tau_entry.bind("<FocusOut>", handle_entry_focus_out)
    cursor_y += item_heights[3] + gaps[3] + extra_gap

    place_mixed_text_on_canvas(
        canvas_widget,
        "ဥပမာ — τ = 50 ms",
        content_left,
        cursor_y,
        example_font_size,
        COLOR_PROFILE_5["foreground_muted"],
    )
    cursor_y += item_heights[4] + gaps[4] + extra_gap

    create_canvas_button(
        canvas_widget,
        content_left,
        cursor_y,
        content_width,
        calculate_button_height,
        "Calculate Frequencies",
        scale_font_px(16, font_scale),
        "bold",
        COLOR_PROFILE_5["button_primary"],
        COLOR_PROFILE_5["button_primary_hover"],
        COLOR_PROFILE_5["accent_yellow"],
        COLOR_PROFILE_5["button_primary_foreground"],
        on_calculate_requested,
        radius=scale_control_px(11, font_scale),
    )
    cursor_y += item_heights[5] + gaps[5] + extra_gap

    create_canvas_button(
        canvas_widget,
        content_left,
        cursor_y,
        content_width,
        checklist_button_height,
        "τ မထည့်မီ စစ်ဆေးရန်  ·  Checklist",
        scale_font_px(14, font_scale),
        "bold",
        COLOR_PROFILE_5["button_secondary"],
        COLOR_PROFILE_5["button_secondary_hover"],
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["button_secondary_foreground"],
        on_checklist_requested,
        radius=scale_control_px(11, font_scale),
    )
    cursor_y += item_heights[6] + gaps[6] + extra_gap

    status_item_id = place_mixed_text_on_canvas(
        canvas_widget,
        status_text,
        content_left,
        cursor_y,
        status_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=content_width,
        line_height_factor=1.5,
    )

    tau_entry.bind("<KeyRelease>", lambda _event: on_calculate_requested())
    tau_entry.bind("<Return>", lambda _event: on_calculate_requested())

    return {
        "tau_variable": tau_variable,
        "tau_entry": tau_entry,
        "status_item_id": status_item_id,
        "status_max_width": content_width,
        "status_color": COLOR_PROFILE_5["foreground_muted"],
        "status_font_size": status_font_size,
    }
