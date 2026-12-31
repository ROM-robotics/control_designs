"""Pipeline tab bar and active tab description rendering."""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

import tkinter as tk
from PIL import Image, ImageDraw, ImageTk

from bw_frequency_app.config.app_content import PIPELINE_TAB_SPECS
from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.layout.responsive_layout import (
    scale_control_px,
    scale_font_px,
    scale_layout_px,
)
from bw_frequency_app.rendering.color_utils import hex_color_to_rgba
from bw_frequency_app.rendering.pil_text import render_mixed_text_image
from bw_frequency_app.ui.canvas_text import MIXED_TEXT_PHOTO_CACHE, get_mixed_text_photo

def create_top_rounded_tab_image(
    width: int,
    height: int,
    title_text: str,
    subtitle_text: str,
    is_active: bool,
    font_scale: float = 1.0,
) -> ImageTk.PhotoImage:
    cache_key = (
        "tab",
        width,
        height,
        title_text,
        subtitle_text,
        is_active,
        font_scale,
    )
    cached_photo = MIXED_TEXT_PHOTO_CACHE.get(cache_key)
    if cached_photo is not None:
        return cached_photo

    supersample = 2
    tab_radius = scale_control_px(12, font_scale)
    outline_width = max(1, scale_control_px(2, font_scale))
    fill_hex = COLOR_PROFILE_5["button_primary"] if is_active else COLOR_PROFILE_5["surface"]
    outline_hex = (
        COLOR_PROFILE_5["accent_yellow"] if is_active else COLOR_PROFILE_5["surface_alt"]
    )
    title_hex = (
        COLOR_PROFILE_5["button_primary_foreground"]
        if is_active
        else COLOR_PROFILE_5["foreground_muted"]
    )
    subtitle_hex = (
        COLOR_PROFILE_5["foreground"] if is_active else COLOR_PROFILE_5["foreground_muted"]
    )

    tab_image = Image.new(
        "RGBA",
        (width * supersample, height * supersample),
        (0, 0, 0, 0),
    )
    drawer = ImageDraw.Draw(tab_image)
    drawer.rounded_rectangle(
        [0, 0, width * supersample - 1, height * supersample + tab_radius * supersample],
        radius=tab_radius * supersample,
        fill=hex_color_to_rgba(fill_hex),
        outline=hex_color_to_rgba(outline_hex),
        width=outline_width * supersample,
    )
    tab_image = tab_image.resize((width, height), Image.Resampling.LANCZOS)

    title_image = render_mixed_text_image(
        title_text,
        scale_font_px(16, font_scale),
        title_hex,
        weight="bold",
        align="center",
    )
    subtitle_image = render_mixed_text_image(
        subtitle_text,
        scale_font_px(11, font_scale),
        subtitle_hex,
        weight="regular",
        align="center",
    )
    tab_image.alpha_composite(
        title_image,
        (
            (width - title_image.width) // 2,
            scale_control_px(12, font_scale),
        ),
    )
    tab_image.alpha_composite(
        subtitle_image,
        (
            (width - subtitle_image.width) // 2,
            scale_control_px(36, font_scale),
        ),
    )
    photo = ImageTk.PhotoImage(tab_image)
    MIXED_TEXT_PHOTO_CACHE[cache_key] = photo
    return photo


def place_centered_colored_segments_on_canvas(
    canvas_widget: tk.Canvas,
    segments: Sequence[Tuple[str, str, int, str]],
    center_x: float,
    center_y: float,
    item_tags: Tuple[str, ...] = (),
) -> None:
    rendered_segments: List[Tuple[ImageTk.PhotoImage, int, int]] = []
    total_width = 0
    max_height = 0
    for text, color_hex, size_px, weight in segments:
        photo = get_mixed_text_photo(
            text,
            size_px,
            color_hex,
            weight=weight,
        )
        rendered_segments.append((photo, photo.width(), photo.height()))
        total_width += photo.width()
        max_height = max(max_height, photo.height())

    current_x = center_x - total_width / 2.0
    for photo, segment_width, segment_height in rendered_segments:
        canvas_widget.create_image(
            current_x,
            center_y,
            image=photo,
            anchor="w",
            tags=item_tags,
        )
        current_x += segment_width


def draw_pipeline_tab_bar_on_canvas(
    canvas_widget: tk.Canvas,
    layout: Dict[str, object],
    active_tab_index: int,
) -> None:
    canvas_widget.delete("pipeline_tabs")
    font_scale = float(layout["font_scale"])
    tab_width = int(layout["tab_width"])
    tab_height = int(layout["tab_height"])
    tab_gap = int(layout["tab_gap"])
    tab_y = int(layout["tab_y"])
    start_x_position = float(layout["tab_start_x"])
    description_font_size = scale_font_px(13, font_scale)

    for tab_index, (tab_title, tab_subtitle, _description) in enumerate(PIPELINE_TAB_SPECS):
        tab_x = int(start_x_position + tab_index * (tab_width + tab_gap))
        tab_tag_name = f"pipeline_tab_{tab_index}"
        tab_photo = create_top_rounded_tab_image(
            tab_width,
            tab_height,
            tab_title,
            tab_subtitle,
            tab_index == active_tab_index,
            font_scale,
        )
        canvas_widget.create_image(
            tab_x,
            tab_y,
            image=tab_photo,
            anchor="nw",
            tags=("pipeline_tabs", tab_tag_name),
        )
        canvas_widget.tag_bind(
            tab_tag_name,
            "<Button-1>",
            lambda _event, clicked_index=tab_index: handle_pipeline_tab_click(
                canvas_widget,
                clicked_index,
            ),
        )
        canvas_widget.tag_bind(
            tab_tag_name,
            "<Enter>",
            lambda _event: canvas_widget.configure(cursor="hand2"),
        )
        canvas_widget.tag_bind(
            tab_tag_name,
            "<Leave>",
            lambda _event: canvas_widget.configure(cursor=""),
        )

    active_title, _active_subtitle, active_description = PIPELINE_TAB_SPECS[
        active_tab_index
    ]
    place_centered_colored_segments_on_canvas(
        canvas_widget,
        [
            (active_title, COLOR_PROFILE_5["accent_yellow"], description_font_size, "bold"),
            ("   —   ", COLOR_PROFILE_5["foreground_muted"], description_font_size, "regular"),
            (
                active_description,
                COLOR_PROFILE_5["foreground_muted"],
                description_font_size,
                "regular",
            ),
        ],
        center_x=float(layout["width"]) / 2.0,
        center_y=int(layout["tab_description_y"]),
        item_tags=("pipeline_tabs",),
    )


def handle_pipeline_tab_click(canvas_widget: tk.Canvas, tab_index: int) -> None:
    canvas_widget.pipeline_active_tab_index = tab_index
    layout = getattr(canvas_widget, "current_layout", None)
    if layout is not None:
        draw_pipeline_tab_bar_on_canvas(canvas_widget, layout, tab_index)
    tab_changed_callback = getattr(
        canvas_widget,
        "on_pipeline_tab_changed",
        None,
    )
    if tab_changed_callback is not None:
        tab_changed_callback(tab_index)
