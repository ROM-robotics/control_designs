"""Hover-capable canvas buttons composed from rounded panel images."""

from __future__ import annotations

from typing import Callable, Optional, Tuple

import tkinter as tk
from PIL import ImageTk

from bw_frequency_app.rendering.pil_text import render_mixed_text_image
from bw_frequency_app.rendering.rounded_panels import create_rounded_panel_image

def compose_button_photo(
    width: int,
    height: int,
    label_text: str,
    label_size_px: int,
    label_weight: str,
    fill_hex: str,
    outline_hex: Optional[str],
    text_color_hex: str,
    radius: int = 10,
) -> ImageTk.PhotoImage:
    button_image = create_rounded_panel_image(
        width,
        height,
        radius,
        fill_hex,
        outline_hex,
        outline_width=1,
    )
    label_image = render_mixed_text_image(
        label_text,
        label_size_px,
        text_color_hex,
        weight=label_weight,
        align="center",
    )
    center_x = (width - label_image.width) // 2
    center_y = (height - label_image.height) // 2
    button_image.alpha_composite(label_image, (center_x, center_y))
    return ImageTk.PhotoImage(button_image)


def create_canvas_button(
    canvas_widget: tk.Canvas,
    x_position: int,
    y_position: int,
    width: int,
    height: int,
    label_text: str,
    label_size_px: int,
    label_weight: str,
    normal_fill_hex: str,
    hover_fill_hex: str,
    outline_hex: Optional[str],
    text_color_hex: str,
    command_callback: Callable[[], None],
    radius: int = 10,
    item_tags: Tuple[str, ...] = (),
) -> int:
    normal_photo = compose_button_photo(
        width,
        height,
        label_text,
        label_size_px,
        label_weight,
        normal_fill_hex,
        outline_hex,
        text_color_hex,
        radius=radius,
    )
    hover_photo = compose_button_photo(
        width,
        height,
        label_text,
        label_size_px,
        label_weight,
        hover_fill_hex,
        outline_hex,
        text_color_hex,
        radius=radius,
    )
    button_item_id = canvas_widget.create_image(
        x_position,
        y_position,
        image=normal_photo,
        anchor="nw",
        tags=item_tags,
    )

    def handle_button_enter(_event: tk.Event) -> None:
        canvas_widget.itemconfigure(button_item_id, image=hover_photo)
        canvas_widget.configure(cursor="hand2")

    def handle_button_leave(_event: tk.Event) -> None:
        canvas_widget.itemconfigure(button_item_id, image=normal_photo)
        canvas_widget.configure(cursor="")

    def handle_button_click(_event: tk.Event) -> None:
        command_callback()

    canvas_widget.tag_bind(button_item_id, "<Enter>", handle_button_enter)
    canvas_widget.tag_bind(button_item_id, "<Leave>", handle_button_leave)
    canvas_widget.tag_bind(button_item_id, "<Button-1>", handle_button_click)
    return button_item_id
