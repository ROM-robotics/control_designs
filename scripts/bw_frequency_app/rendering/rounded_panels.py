"""Rounded panel image creation with alpha and outline support."""

from __future__ import annotations

from typing import Optional

from PIL import Image, ImageDraw

from bw_frequency_app.rendering.color_utils import hex_color_to_rgba

def create_rounded_panel_image(
    width: int,
    height: int,
    radius: int,
    fill_hex: str,
    outline_hex: Optional[str],
    outline_width: int = 1,
    supersample: int = 2,
    fill_alpha: int = 255,
    outline_alpha: int = 255,
) -> Image.Image:
    scaled_width = width * supersample
    scaled_height = height * supersample
    panel_image = Image.new("RGBA", (scaled_width, scaled_height), (0, 0, 0, 0))
    drawer = ImageDraw.Draw(panel_image)
    drawer.rounded_rectangle(
        [0, 0, scaled_width - 1, scaled_height - 1],
        radius=radius * supersample,
        fill=hex_color_to_rgba(fill_hex, fill_alpha),
        outline=(
            hex_color_to_rgba(outline_hex, outline_alpha) if outline_hex else None
        ),
        width=outline_width * supersample if outline_hex else 0,
    )
    return panel_image.resize((width, height), Image.Resampling.LANCZOS)

