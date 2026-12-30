"""Cached, downscaled background photo composition for responsive windows."""

from __future__ import annotations

from typing import Dict, Optional, Sequence, Tuple

from PIL import Image, ImageTk

from bw_frequency_app.config.layout_constants import (
    MAX_BACKGROUND_RENDER_HEIGHT,
    MAX_BACKGROUND_RENDER_WIDTH,
)
from bw_frequency_app.rendering.background_scene import (
    compose_profile_five_background_image,
)

Bounds = Tuple[int, int, int, int]


def scale_bounds_to_render_size(
    bounds: Bounds,
    scale_x: float,
    scale_y: float,
) -> Bounds:
    left, top, right, bottom = bounds
    return (
        int(round(left * scale_x)),
        int(round(top * scale_y)),
        int(round(right * scale_x)),
        int(round(bottom * scale_y)),
    )


def compute_background_render_factor(width: int, height: int) -> float:
    safe_width = max(1, width)
    safe_height = max(1, height)
    return min(
        1.0,
        MAX_BACKGROUND_RENDER_WIDTH / safe_width,
        MAX_BACKGROUND_RENDER_HEIGHT / safe_height,
    )


def render_optimized_background_image(
    width: int,
    height: int,
    panel_bounds: Bounds,
    layout_scale: float,
    card_bounds_list: Sequence[Bounds] = (),
    row_bounds_list: Sequence[Bounds] = (),
) -> Image.Image:
    render_factor = compute_background_render_factor(width, height)
    if render_factor >= 0.999:
        return compose_profile_five_background_image(
            width,
            height,
            panel_bounds,
            layout_scale,
            card_bounds_list,
            row_bounds_list,
            panel_supersample=2,
        )

    render_width = max(1, int(round(width * render_factor)))
    render_height = max(1, int(round(height * render_factor)))
    scale_x = render_width / max(1, width)
    scale_y = render_height / max(1, height)
    scaled_panel_bounds = scale_bounds_to_render_size(
        panel_bounds,
        scale_x,
        scale_y,
    )
    scaled_card_bounds = [
        scale_bounds_to_render_size(bounds, scale_x, scale_y)
        for bounds in card_bounds_list
    ]
    scaled_row_bounds = [
        scale_bounds_to_render_size(bounds, scale_x, scale_y)
        for bounds in row_bounds_list
    ]
    small_image = compose_profile_five_background_image(
        render_width,
        render_height,
        scaled_panel_bounds,
        layout_scale * min(scale_x, scale_y),
        scaled_card_bounds,
        scaled_row_bounds,
        panel_supersample=1 if render_factor <= 0.9 else 2,
    )
    return small_image.resize((width, height), Image.Resampling.BICUBIC)


class BackgroundPhotoProvider:
    """Reuses the last rendered background; rebuilds only for new geometry."""

    def __init__(self, max_cached_entries: int = 2) -> None:
        self._max_cached_entries = max(1, int(max_cached_entries))
        self._photo_cache: Dict[Tuple[object, ...], ImageTk.PhotoImage] = {}
        self._cache_order: list[Tuple[object, ...]] = []

    def get_photo(
        self,
        width: int,
        height: int,
        panel_bounds: Bounds,
        layout_scale: float,
        card_bounds_list: Sequence[Bounds] = (),
        row_bounds_list: Sequence[Bounds] = (),
    ) -> ImageTk.PhotoImage:
        cache_key = (
            width,
            height,
            panel_bounds,
            round(layout_scale, 4),
            tuple(card_bounds_list),
            tuple(row_bounds_list),
        )
        cached_photo = self._photo_cache.get(cache_key)
        if cached_photo is not None:
            return cached_photo

        background_image = render_optimized_background_image(
            width,
            height,
            panel_bounds,
            layout_scale,
            card_bounds_list,
            row_bounds_list,
        )
        photo = ImageTk.PhotoImage(background_image)
        self._store_photo(cache_key, photo)
        return photo

    def _store_photo(
        self,
        cache_key: Tuple[object, ...],
        photo: ImageTk.PhotoImage,
    ) -> None:
        self._photo_cache[cache_key] = photo
        self._cache_order.append(cache_key)
        while len(self._cache_order) > self._max_cached_entries:
            oldest_key = self._cache_order.pop(0)
            self._photo_cache.pop(oldest_key, None)
