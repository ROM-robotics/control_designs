"""Matplotlib mathtext rendering to transparent RGBA equation images."""

from __future__ import annotations

import io
from typing import Dict, Tuple

from PIL import Image

import matplotlib

matplotlib.use("Agg")
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

LATEX_BASE_IMAGE_CACHE: Dict[Tuple[str, str], Image.Image] = {}

def render_latex_base_image(latex_text: str, color_hex: str) -> Image.Image:
    cache_key = (latex_text, color_hex)
    cached_image = LATEX_BASE_IMAGE_CACHE.get(cache_key)
    if cached_image is not None:
        return cached_image

    figure = Figure(figsize=(0.01, 0.01), dpi=300)
    figure.patch.set_alpha(0.0)
    canvas = FigureCanvasAgg(figure)
    figure.text(0, 0, f"${latex_text}$", fontsize=18, color=color_hex)
    canvas.draw()
    png_buffer = io.BytesIO()
    figure.savefig(
        png_buffer,
        format="png",
        transparent=True,
        bbox_inches="tight",
        pad_inches=0.02,
        dpi=300,
    )
    png_buffer.seek(0)
    equation_image = Image.open(png_buffer).convert("RGBA")
    LATEX_BASE_IMAGE_CACHE[cache_key] = equation_image
    return equation_image

