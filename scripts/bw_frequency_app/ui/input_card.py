"""Tab-aware input card with tau, sample-frequency and guide modes."""

from __future__ import annotations

from typing import Callable, Dict, Optional

import tkinter as tk

from bw_frequency_app.config.app_content import get_tab_input_spec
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

TAB_CONTENT_TAGS = ("tab_content", "input_card")


def create_borderless_input_entry(
    canvas_widget: tk.Canvas,
    input_variable: tk.StringVar,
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
        textvariable=input_variable,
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
        tags=TAB_CONTENT_TAGS + ("input_entry_area",),
    )
    return entry_widget


def place_input_card_text(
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


def calculate_two_line_status_height(status_font_size: int) -> int:
    return measure_mixed_text_height(
        "တွက်ချက်ပြီးပါပြီ။\nတွက်ချက်ပြီးပါပြီ။",
        status_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        line_height_factor=1.5,
    )


def calculate_entry_card_metrics(
    font_scale: float,
    has_checklist: bool,
) -> Dict[str, object]:
    metrics: Dict[str, object] = {
        "label_font_size": scale_font_px(11, font_scale),
        "heading_font_size": scale_font_px(22, font_scale),
        "description_font_size": scale_font_px(12, font_scale),
        "example_font_size": scale_font_px(12, font_scale),
        "status_font_size": scale_font_px(12, font_scale),
        "input_box_height": scale_control_px(54, font_scale),
        "calculate_button_height": scale_control_px(48, font_scale),
        "checklist_button_height": scale_control_px(44, font_scale),
        "top_padding": scale_control_px(18, font_scale),
        "bottom_padding": scale_control_px(18, font_scale),
        "base_gaps": [8, 12, 18, 8, 12],
    }
    if has_checklist:
        metrics["base_gaps"] = [8, 12, 18, 8, 12, 8]
    metrics["base_gaps"] = list(metrics["base_gaps"]) + [12]
    metrics["gaps"] = [
        scale_control_px(int(gap), font_scale)
        for gap in metrics["base_gaps"]
    ]
    return metrics


def compute_entry_card_item_heights(
    metrics: Dict[str, object],
    input_spec: Dict[str, object],
    content_width: int,
) -> list[int]:
    status_font_size = int(metrics["status_font_size"])
    return [
        measure_mixed_text_height(
            str(input_spec["label"]),
            int(metrics["label_font_size"]),
            COLOR_PROFILE_5["foreground_muted"],
            weight="bold",
        ),
        measure_mixed_text_height(
            str(input_spec["heading"]),
            int(metrics["heading_font_size"]),
            COLOR_PROFILE_5["foreground"],
            weight="bold",
        ),
        measure_mixed_text_height(
            str(input_spec["description"]),
            int(metrics["description_font_size"]),
            COLOR_PROFILE_5["foreground_muted"],
            max_width_px=content_width,
            line_height_factor=1.5,
        ),
        int(metrics["input_box_height"]),
        measure_mixed_text_height(
            str(input_spec["example"]),
            int(metrics["example_font_size"]),
            COLOR_PROFILE_5["foreground_muted"],
        ),
        int(metrics["calculate_button_height"]),
        *(
            [int(metrics["checklist_button_height"])]
            if input_spec.get("checklist_label")
            else []
        ),
        calculate_two_line_status_height(status_font_size),
    ]


def shrink_metrics_by_ratio(
    metrics: Dict[str, object],
    shrink_ratio: float,
) -> Dict[str, object]:
    compact_metrics = dict(metrics)
    for key in (
        "label_font_size",
        "heading_font_size",
        "description_font_size",
        "example_font_size",
        "status_font_size",
    ):
        compact_metrics[key] = max(8, int(round(int(metrics[key]) * shrink_ratio)))
    for key in (
        "input_box_height",
        "calculate_button_height",
        "checklist_button_height",
        "top_padding",
        "bottom_padding",
    ):
        compact_metrics[key] = max(
            1,
            int(round(int(metrics[key]) * shrink_ratio)),
        )
    compact_metrics["gaps"] = [
        max(4, int(round(int(gap) * shrink_ratio)))
        for gap in metrics["gaps"]
    ]
    compact_metrics["base_gaps"] = list(metrics["base_gaps"])
    return compact_metrics


def fit_entry_card_metrics_to_height(
    metrics: Dict[str, object],
    input_spec: Dict[str, object],
    content_width: int,
    available_height: int,
) -> tuple[Dict[str, object], list[int]]:
    fitted_metrics = metrics
    item_heights = compute_entry_card_item_heights(
        fitted_metrics,
        input_spec,
        content_width,
    )
    for _attempt in range(8):
        desired_height = sum(item_heights) + sum(fitted_metrics["gaps"])
        if desired_height <= available_height:
            break
        shrink_ratio = max(
            0.5,
            (available_height / float(desired_height)) * 0.98,
        )
        fitted_metrics = shrink_metrics_by_ratio(
            fitted_metrics,
            shrink_ratio,
        )
        item_heights = compute_entry_card_item_heights(
            fitted_metrics,
            input_spec,
            content_width,
        )
    return fitted_metrics, item_heights


def build_entry_input_card_content(
    canvas_widget: tk.Canvas,
    layout: Dict[str, object],
    input_spec: Dict[str, object],
    input_variable: tk.StringVar,
    on_calculate_requested: Callable[[], None],
    on_checklist_requested: Callable[[], None],
) -> Dict[str, object]:
    font_scale = float(layout["font_scale"])
    card_left, card_top, card_right, card_bottom = layout["input_card_bounds"]
    padding_x = scale_control_px(26, font_scale)
    content_left = card_left + padding_x
    content_width = card_right - card_left - 2 * padding_x
    has_checklist = bool(input_spec.get("checklist_label"))

    metrics = calculate_entry_card_metrics(
        font_scale,
        has_checklist,
    )
    top_padding = int(metrics["top_padding"])
    bottom_padding = int(metrics["bottom_padding"])
    available_height = (
        card_bottom - card_top - top_padding - bottom_padding
    )
    metrics, item_heights = fit_entry_card_metrics_to_height(
        metrics,
        input_spec,
        content_width,
        available_height,
    )
    top_padding = int(metrics["top_padding"])
    bottom_padding = int(metrics["bottom_padding"])
    gaps = list(metrics["gaps"])
    positions: list[int] = []
    cursor_y = card_top + top_padding
    for item_index, item_height in enumerate(item_heights):
        positions.append(cursor_y)
        cursor_y += item_height
        if item_index < len(gaps):
            cursor_y += gaps[item_index]

    label_font_size = int(metrics["label_font_size"])
    heading_font_size = int(metrics["heading_font_size"])
    description_font_size = int(metrics["description_font_size"])
    example_font_size = int(metrics["example_font_size"])
    status_font_size = int(metrics["status_font_size"])
    input_box_height = int(metrics["input_box_height"])
    calculate_button_height = int(metrics["calculate_button_height"])
    checklist_button_height = int(metrics["checklist_button_height"])

    description_text = str(input_spec["description"])
    status_text = str(input_spec["status_idle"])
    checklist_label = input_spec.get("checklist_label")

    place_input_card_text(
        canvas_widget,
        str(input_spec["label"]),
        content_left,
        positions[0],
        label_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
    )
    place_input_card_text(
        canvas_widget,
        str(input_spec["heading"]),
        content_left,
        positions[1],
        heading_font_size,
        COLOR_PROFILE_5["foreground"],
        weight="bold",
    )
    place_input_card_text(
        canvas_widget,
        description_text,
        content_left,
        positions[2],
        description_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=content_width,
        line_height_factor=1.5,
    )

    input_box_x = content_left
    input_box_y = positions[3]
    input_box_radius = scale_control_px(12, font_scale)
    input_box_fill = COLOR_PROFILE_5["background"]
    normal_outline_photo = get_rounded_panel_photo(
        content_width,
        input_box_height,
        input_box_radius,
        input_box_fill,
        COLOR_PROFILE_5["surface_alt"],
    )
    focus_outline_photo = get_rounded_panel_photo(
        content_width,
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
        tags=TAB_CONTENT_TAGS + ("input_entry_area",),
    )

    box_center_y = input_box_y + input_box_height / 2.0
    place_input_card_text(
        canvas_widget,
        str(input_spec["prefix"]),
        input_box_x + scale_control_px(18, font_scale),
        box_center_y,
        max(8, heading_font_size - 2),
        COLOR_PROFILE_5["accent_yellow"],
        weight="bold",
        anchor="w",
    )
    input_box_width = content_width
    entry_left = input_box_x + scale_control_px(76, font_scale)
    entry_width = max(
        scale_control_px(60, font_scale),
        input_box_width
        - scale_control_px(76, font_scale)
        - scale_control_px(56, font_scale),
    )
    entry_height = max(
        scale_control_px(26, font_scale),
        input_box_height - scale_control_px(12, font_scale),
    )
    input_entry = create_borderless_input_entry(
        canvas_widget,
        input_variable,
        entry_left,
        box_center_y,
        entry_width,
        entry_height,
        max(8, int(round(scale_font_px(17, font_scale) * (
            heading_font_size / max(1, scale_font_px(22, font_scale))
        )))),
        input_box_fill,
        COLOR_PROFILE_5["foreground"],
        COLOR_PROFILE_5["accent_yellow"],
    )
    place_input_card_text(
        canvas_widget,
        str(input_spec["unit"]),
        input_box_x + input_box_width - scale_control_px(20, font_scale),
        box_center_y,
        max(8, int(round(scale_font_px(15, font_scale) * (
            heading_font_size / max(1, scale_font_px(22, font_scale))
        )))),
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
        anchor="e",
    )

    def focus_input_entry(_event: Optional[tk.Event] = None) -> str:
        input_entry.focus_force()
        input_entry.icursor("end")
        return "break"

    canvas_widget.tag_bind("input_entry_area", "<Button-1>", focus_input_entry)
    input_entry.bind("<Button-1>", lambda _event: input_entry.focus_set())
    input_entry.configure(takefocus=True, cursor="xterm")

    def handle_entry_focus_in(_event: tk.Event) -> None:
        canvas_widget.itemconfigure(input_box_item, image=focus_outline_photo)

    def handle_entry_focus_out(_event: tk.Event) -> None:
        canvas_widget.itemconfigure(input_box_item, image=normal_outline_photo)

    input_entry.bind("<FocusIn>", handle_entry_focus_in)
    input_entry.bind("<FocusOut>", handle_entry_focus_out)

    place_input_card_text(
        canvas_widget,
        str(input_spec["example"]),
        content_left,
        positions[4],
        example_font_size,
        COLOR_PROFILE_5["foreground_muted"],
    )
    create_canvas_button(
        canvas_widget,
        content_left,
        positions[5],
        content_width,
        calculate_button_height,
        str(input_spec["calculate_label"]),
        max(8, int(round(scale_font_px(15, font_scale) * (
            calculate_button_height
            / max(1, scale_control_px(48, font_scale))
        )))),
        "bold",
        COLOR_PROFILE_5["button_primary"],
        COLOR_PROFILE_5["button_primary_hover"],
        COLOR_PROFILE_5["accent_yellow"],
        COLOR_PROFILE_5["button_primary_foreground"],
        on_calculate_requested,
        radius=scale_control_px(11, font_scale),
        item_tags=TAB_CONTENT_TAGS,
    )
    if checklist_label:
        create_canvas_button(
            canvas_widget,
            content_left,
            positions[6],
            content_width,
            checklist_button_height,
            str(checklist_label),
            max(8, int(round(scale_font_px(13, font_scale) * (
                checklist_button_height
                / max(1, scale_control_px(44, font_scale))
            )))),
            "bold",
            COLOR_PROFILE_5["button_secondary"],
            COLOR_PROFILE_5["button_secondary_hover"],
            COLOR_PROFILE_5["foreground_muted"],
            COLOR_PROFILE_5["button_secondary_foreground"],
            on_checklist_requested,
            radius=scale_control_px(11, font_scale),
            item_tags=TAB_CONTENT_TAGS,
        )

    status_bottom_y = card_bottom - bottom_padding
    status_item_id = place_input_card_text(
        canvas_widget,
        status_text,
        content_left,
        status_bottom_y,
        status_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=content_width,
        line_height_factor=1.5,
        anchor="sw",
    )

    input_entry.bind(
        "<KeyRelease>",
        lambda _event: on_calculate_requested(),
    )
    input_entry.bind(
        "<Return>",
        lambda _event: on_calculate_requested(),
    )
    return {
        "input_mode": str(input_spec["mode"]),
        "entry": input_entry,
        "status_item_id": status_item_id,
        "status_max_width": content_width,
        "status_font_size": status_font_size,
        "status_idle_text": status_text,
        "status_reserved_height": calculate_two_line_status_height(
            status_font_size,
        ),
    }


def build_navigation_guide_card_content(
    canvas_widget: tk.Canvas,
    layout: Dict[str, object],
    input_spec: Dict[str, object],
) -> Dict[str, object]:
    font_scale = float(layout["font_scale"])
    card_left, card_top, card_right, card_bottom = layout["input_card_bounds"]
    padding_x = scale_control_px(26, font_scale)
    content_left = card_left + padding_x
    content_width = card_right - card_left - 2 * padding_x
    top_padding = scale_control_px(20, font_scale)

    label_font_size = scale_font_px(11, font_scale)
    heading_font_size = scale_font_px(24, font_scale)
    body_font_size = scale_font_px(13, font_scale)

    cursor_y = card_top + top_padding
    place_input_card_text(
        canvas_widget,
        str(input_spec["label"]),
        content_left,
        cursor_y,
        label_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
    )
    cursor_y += scale_control_px(28, font_scale)
    place_input_card_text(
        canvas_widget,
        str(input_spec["heading"]),
        content_left,
        cursor_y,
        heading_font_size,
        COLOR_PROFILE_5["foreground"],
        weight="bold",
    )
    cursor_y += scale_control_px(46, font_scale)
    description_text = str(input_spec["description"])
    description_height = measure_mixed_text_height(
        description_text,
        body_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=content_width,
        line_height_factor=1.55,
    )
    place_input_card_text(
        canvas_widget,
        description_text,
        content_left,
        cursor_y,
        body_font_size,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=content_width,
        line_height_factor=1.55,
    )
    cursor_y += description_height + scale_control_px(24, font_scale)

    guide_lines = list(input_spec.get("guide_lines", []))
    for line_text in guide_lines:
        line_height = measure_mixed_text_height(
            line_text,
            body_font_size,
            COLOR_PROFILE_5["foreground"],
            max_width_px=content_width,
            line_height_factor=1.5,
        )
        if cursor_y + line_height > card_bottom - top_padding:
            break
        place_input_card_text(
            canvas_widget,
            line_text,
            content_left,
            cursor_y,
            body_font_size,
            COLOR_PROFILE_5["foreground"],
            max_width_px=content_width,
            line_height_factor=1.5,
        )
        cursor_y += line_height + scale_control_px(14, font_scale)

    return {
        "input_mode": "navigation",
        "entry": None,
        "status_item_id": None,
        "status_max_width": content_width,
        "status_font_size": body_font_size,
        "status_idle_text": "",
    }


def build_input_card_content(
    canvas_widget: tk.Canvas,
    layout: Dict[str, object],
    tau_variable: tk.StringVar,
    sample_frequency_variable: tk.StringVar,
    active_tab_index: int,
    on_calculate_requested: Callable[[], None],
    on_checklist_requested: Callable[[], None],
) -> Dict[str, object]:
    """Build the input or guide card for the active pipeline tab."""
    input_spec = get_tab_input_spec(active_tab_index)
    if input_spec["mode"] == "navigation":
        return build_navigation_guide_card_content(
            canvas_widget,
            layout,
            input_spec,
        )
    input_variable = (
        tau_variable
        if input_spec["mode"] == "tau"
        else sample_frequency_variable
    )
    return build_entry_input_card_content(
        canvas_widget,
        layout,
        input_spec,
        input_variable,
        on_calculate_requested,
        on_checklist_requested,
    )
