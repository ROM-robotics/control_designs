"""Canvas helpers for PIL-rendered text, LaTeX equations and rounded panels."""

from __future__ import annotations

from typing import Dict, Optional, Tuple

import tkinter as tk
from PIL import Image, ImageTk

from bw_frequency_app.rendering.latex_renderer import render_latex_base_image
from bw_frequency_app.rendering.pil_text import render_mixed_text_image
from bw_frequency_app.rendering.rounded_panels import create_rounded_panel_image

MIXED_TEXT_PHOTO_CACHE: Dict[Tuple[object, ...], ImageTk.PhotoImage] = {}
LATEX_PHOTO_CACHE: Dict[Tuple[object, ...], ImageTk.PhotoImage] = {}
ROUNDED_PANEL_PHOTO_CACHE: Dict[Tuple[object, ...], ImageTk.PhotoImage] = {}

def get_mixed_text_photo(
    text: str,
    size_px: int,
    color_hex: str,
    weight: str = "regular",
    max_width_px: Optional[float] = None,
    align: str = "left",
    line_height_factor: float = 1.5,
) -> ImageTk.PhotoImage:
    cache_key = (
        text,
        size_px,
        color_hex,
        weight,
        max_width_px,
        align,
        line_height_factor,
    )
    cached_photo = MIXED_TEXT_PHOTO_CACHE.get(cache_key)
    if cached_photo is not None:
        return cached_photo
    text_image = render_mixed_text_image(
        text,
        size_px,
        color_hex,
        weight=weight,
        max_width_px=max_width_px,
        align=align,
        line_height_factor=line_height_factor,
    )
    photo = ImageTk.PhotoImage(text_image)
    MIXED_TEXT_PHOTO_CACHE[cache_key] = photo
    return photo


def place_mixed_text_on_canvas(
    canvas_widget: tk.Canvas,
    text: str,
    x_position: float,
    y_position: float,
    size_px: int,
    color_hex: str,
    weight: str = "regular",
    max_width_px: Optional[float] = None,
    align: str = "left",
    anchor: str = "nw",
    line_height_factor: float = 1.5,
    item_tags: Tuple[str, ...] = (),
) -> int:
    photo = get_mixed_text_photo(
        text,
        size_px,
        color_hex,
        weight=weight,
        max_width_px=max_width_px,
        align=align,
        line_height_factor=line_height_factor,
    )
    return canvas_widget.create_image(
        x_position,
        y_position,
        image=photo,
        anchor=anchor,
        tags=item_tags,
    )


def measure_mixed_text_height(
    text: str,
    size_px: int,
    color_hex: str,
    weight: str = "regular",
    max_width_px: Optional[float] = None,
    line_height_factor: float = 1.5,
) -> int:
    photo = get_mixed_text_photo(
        text,
        size_px,
        color_hex,
        weight=weight,
        max_width_px=max_width_px,
        line_height_factor=line_height_factor,
    )
    return photo.height()


def update_mixed_text_canvas_item(
    canvas_widget: tk.Canvas,
    item_id: int,
    text: str,
    size_px: int,
    color_hex: str,
    weight: str = "regular",
    max_width_px: Optional[float] = None,
    line_height_factor: float = 1.5,
) -> None:
    photo = get_mixed_text_photo(
        text,
        size_px,
        color_hex,
        weight=weight,
        max_width_px=max_width_px,
        line_height_factor=line_height_factor,
    )
    canvas_widget.itemconfigure(item_id, image=photo)


def get_latex_equation_photo(
    latex_text: str,
    target_height_px: int,
    color_hex: str,
    max_width_px: Optional[int] = None,
) -> ImageTk.PhotoImage:
    cache_key = (latex_text, target_height_px, color_hex, max_width_px)
    cached_photo = LATEX_PHOTO_CACHE.get(cache_key)
    if cached_photo is not None:
        return cached_photo

    base_image = render_latex_base_image(latex_text, color_hex)
    scale_ratio = target_height_px / base_image.height
    new_width = max(1, int(round(base_image.width * scale_ratio)))
    new_height = target_height_px
    if max_width_px is not None and new_width > max_width_px:
        scale_ratio = max_width_px / base_image.width
        new_width = max_width_px
        new_height = max(1, int(round(base_image.height * scale_ratio)))
    resized_image = base_image.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS,
    )
    photo = ImageTk.PhotoImage(resized_image)
    LATEX_PHOTO_CACHE[cache_key] = photo
    return photo


def place_latex_equation_on_canvas(
    canvas_widget: tk.Canvas,
    latex_text: str,
    x_position: float,
    y_position: float,
    target_height_px: int,
    color_hex: str,
    max_width_px: Optional[int] = None,
    anchor: str = "center",
    item_tags: Tuple[str, ...] = (),
) -> int:
    photo = get_latex_equation_photo(
        latex_text,
        target_height_px,
        color_hex,
        max_width_px,
    )
    return canvas_widget.create_image(
        x_position,
        y_position,
        image=photo,
        anchor=anchor,
        tags=item_tags,
    )


def get_rounded_panel_photo(
    width: int,
    height: int,
    radius: int,
    fill_hex: str,
    outline_hex: Optional[str],
    outline_width: int = 1,
) -> ImageTk.PhotoImage:
    cache_key = (width, height, radius, fill_hex, outline_hex, outline_width)
    cached_photo = ROUNDED_PANEL_PHOTO_CACHE.get(cache_key)
    if cached_photo is not None:
        return cached_photo
    panel_image = create_rounded_panel_image(
        width,
        height,
        radius,
        fill_hex,
        outline_hex,
        outline_width=outline_width,
    )
    photo = ImageTk.PhotoImage(panel_image)
    ROUNDED_PANEL_PHOTO_CACHE[cache_key] = photo
    return photo


def place_rounded_panel_on_canvas(
    canvas_widget: tk.Canvas,
    x_position: int,
    y_position: int,
    width: int,
    height: int,
    radius: int,
    fill_hex: str,
    outline_hex: Optional[str],
    outline_width: int = 1,
    item_tags: Tuple[str, ...] = (),
) -> int:
    photo = get_rounded_panel_photo(
        width,
        height,
        radius,
        fill_hex,
        outline_hex,
        outline_width=outline_width,
    )
    return canvas_widget.create_image(
        x_position,
        y_position,
        image=photo,
        anchor="nw",
        tags=item_tags,
    )
