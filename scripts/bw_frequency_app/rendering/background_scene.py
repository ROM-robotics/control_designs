"""Frosted-glass background composition for color profile 5."""

from __future__ import annotations

from typing import List, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFilter

from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.layout.responsive_layout import scale_layout_px
from bw_frequency_app.rendering.color_utils import (
    blend_two_rgb_colors,
    hex_color_to_rgba,
)
from bw_frequency_app.rendering.rounded_panels import create_rounded_panel_image

def create_vertical_fade_mask(
    image_width: int,
    image_height: int,
    opaque_until_y: int,
    fade_end_y: int,
) -> Image.Image:
    fade_values: List[int] = []
    for y_coordinate in range(image_height):
        if y_coordinate <= opaque_until_y:
            fade_values.append(255)
        elif y_coordinate >= fade_end_y:
            fade_values.append(0)
        else:
            progress = (y_coordinate - opaque_until_y) / max(1, fade_end_y - opaque_until_y)
            fade_values.append(int(round(255 * (1.0 - progress))))
    mask_column = Image.new("L", (1, image_height))
    mask_column.putdata(fade_values)
    return mask_column.resize((image_width, image_height))


def create_profile_five_gradient_layer(image_width: int, image_height: int) -> Image.Image:
    gradient_start_rgb = hex_color_to_rgba(COLOR_PROFILE_5["background_gradient_start"])[:3]
    gradient_end_rgb = hex_color_to_rgba(COLOR_PROFILE_5["background_gradient_end"])[:3]
    gradient_layer = Image.new("RGBA", (image_width, image_height))
    gradient_drawer = ImageDraw.Draw(gradient_layer)
    last_x_index = max(1, image_width - 1)
    for x_coordinate in range(image_width):
        blended_rgb = blend_two_rgb_colors(
            gradient_start_rgb,
            gradient_end_rgb,
            x_coordinate / last_x_index,
        )
        gradient_drawer.line(
            [(x_coordinate, 0), (x_coordinate, image_height)],
            fill=blended_rgb + (255,),
        )
    return gradient_layer


def create_soft_glow_layer(
    image_width: int,
    image_height: int,
    scale: float = 1.0,
) -> Image.Image:
    layer_factor = 0.5
    layer_width = max(1, int(round(image_width * layer_factor)))
    layer_height = max(1, int(round(image_height * layer_factor)))
    glow_layer = Image.new("RGBA", (layer_width, layer_height), (0, 0, 0, 0))
    glow_drawer = ImageDraw.Draw(glow_layer)
    glow_drawer.ellipse(
        [
            -0.153 * layer_width,
            -0.342 * layer_height,
            0.441 * layer_width,
            0.474 * layer_height,
        ],
        fill=(10, 73, 152, 150),
    )
    glow_drawer.ellipse(
        [
            0.559 * layer_width,
            -0.211 * layer_height,
            1.186 * layer_width,
            0.553 * layer_height,
        ],
        fill=(21, 66, 127, 145),
    )
    glow_drawer.ellipse(
        [
            0.40 * layer_width,
            0.368 * layer_height,
            0.80 * layer_width,
            1.053 * layer_height,
        ],
        fill=(10, 73, 152, 120),
    )
    glow_drawer.ellipse(
        [
            0.66 * layer_width,
            0.513 * layer_height,
            0.84 * layer_width,
            0.842 * layer_height,
        ],
        fill=(248, 245, 6, 18),
    )
    blur_radius = max(6, int(round(72 * scale * layer_factor)))
    blurred_layer = glow_layer.filter(ImageFilter.GaussianBlur(blur_radius))
    return blurred_layer.resize((image_width, image_height), Image.Resampling.BILINEAR)


def create_blurred_backdrop_detail_layer(
    image_width: int,
    image_height: int,
    scale: float = 1.0,
) -> Image.Image:
    layer_factor = 0.5
    layer_width = max(1, int(round(image_width * layer_factor)))
    layer_height = max(1, int(round(image_height * layer_factor)))
    detail_layer = Image.new("RGBA", (layer_width, layer_height), (0, 0, 0, 0))
    drawer = ImageDraw.Draw(detail_layer)

    def draw_soft_ellipse(
        center_x_ratio: float,
        center_y_ratio: float,
        radius_x_ratio: float,
        radius_y_ratio: float,
        fill_color: Tuple[int, int, int, int],
    ) -> None:
        center_x = center_x_ratio * layer_width
        center_y = center_y_ratio * layer_height
        radius_x = radius_x_ratio * layer_width
        radius_y = radius_y_ratio * layer_height
        drawer.ellipse(
            [
                center_x - radius_x,
                center_y - radius_y,
                center_x + radius_x,
                center_y + radius_y,
            ],
            fill=fill_color,
        )

    draw_soft_ellipse(0.31, 0.62, 0.17, 0.29, (120, 135, 155, 175))
    draw_soft_ellipse(0.55, 0.48, 0.15, 0.22, (10, 90, 180, 200))
    draw_soft_ellipse(0.73, 0.62, 0.14, 0.18, (21, 77, 145, 175))
    draw_soft_ellipse(0.63, 0.40, 0.13, 0.12, (200, 215, 235, 105))
    draw_soft_ellipse(0.46, 0.74, 0.12, 0.16, (8, 18, 38, 205))
    draw_soft_ellipse(0.66, 0.55, 0.065, 0.09, (252, 91, 24, 130))
    draw_soft_ellipse(0.48, 0.61, 0.06, 0.06, (248, 245, 6, 82))
    draw_soft_ellipse(0.52, 0.84, 0.18, 0.14, (10, 22, 44, 190))
    blur_radius = max(7, int(round(40 * scale * layer_factor)))
    blurred_layer = detail_layer.filter(ImageFilter.GaussianBlur(blur_radius))
    return blurred_layer.resize((image_width, image_height), Image.Resampling.BILINEAR)


def create_glass_shadow_layer(
    image_width: int,
    image_height: int,
    panel_bounds: Tuple[int, int, int, int],
    scale: float = 1.0,
) -> Image.Image:
    layer_factor = 0.5
    layer_width = max(1, int(round(image_width * layer_factor)))
    layer_height = max(1, int(round(image_height * layer_factor)))
    layer_scale = scale * layer_factor
    left, top, right, bottom = panel_bounds
    left = left * layer_factor
    top = top * layer_factor
    right = right * layer_factor
    bottom = bottom * layer_factor
    shadow_layer = Image.new("RGBA", (layer_width, layer_height), (0, 0, 0, 0))
    shadow_drawer = ImageDraw.Draw(shadow_layer)
    shadow_drawer.rounded_rectangle(
        [
            left + 8 * layer_scale,
            top + 14 * layer_scale,
            right + 8 * layer_scale,
            bottom + 18 * layer_scale,
        ],
        radius=max(2, scale_layout_px(30, layer_scale)),
        fill=(0, 0, 0, 125),
    )
    blur_radius = max(3, int(round(20 * layer_scale)))
    blurred_layer = shadow_layer.filter(ImageFilter.GaussianBlur(blur_radius))
    return blurred_layer.resize((image_width, image_height), Image.Resampling.BILINEAR)


def create_card_shadow_layer(
    image_width: int,
    image_height: int,
    card_bounds_list: Sequence[Tuple[int, int, int, int]],
    scale: float = 1.0,
) -> Image.Image:
    layer_factor = 0.5
    layer_width = max(1, int(round(image_width * layer_factor)))
    layer_height = max(1, int(round(image_height * layer_factor)))
    layer_scale = scale * layer_factor
    shadow_layer = Image.new("RGBA", (layer_width, layer_height), (0, 0, 0, 0))
    drawer = ImageDraw.Draw(shadow_layer)
    for left, top, right, bottom in card_bounds_list:
        drawer.rounded_rectangle(
            [
                left * layer_factor + 5 * layer_scale,
                top * layer_factor + 8 * layer_scale,
                right * layer_factor + 5 * layer_scale,
                bottom * layer_factor + 10 * layer_scale,
            ],
            radius=max(2, scale_layout_px(20, layer_scale)),
            fill=(0, 0, 0, 95),
        )
    blur_radius = max(3, int(round(14 * layer_scale)))
    blurred_layer = shadow_layer.filter(ImageFilter.GaussianBlur(blur_radius))
    return blurred_layer.resize((image_width, image_height), Image.Resampling.BILINEAR)


def create_rounded_rectangle_mask(
    width: int,
    height: int,
    radius: int,
    supersample: int = 2,
) -> Image.Image:
    scaled_width = max(1, width * supersample)
    scaled_height = max(1, height * supersample)
    mask_image = Image.new("L", (scaled_width, scaled_height), 0)
    mask_drawer = ImageDraw.Draw(mask_image)
    mask_drawer.rounded_rectangle(
        [0, 0, scaled_width - 1, scaled_height - 1],
        radius=radius * supersample,
        fill=255,
    )
    return mask_image.resize((width, height), Image.Resampling.LANCZOS)


def apply_frosted_glass_blur(
    scene_image: Image.Image,
    panel_bounds: Tuple[int, int, int, int],
    radius: int,
    mask_radius: int = 28,
) -> Image.Image:
    left, top, right, bottom = [int(round(value)) for value in panel_bounds]
    left = max(0, left)
    top = max(0, top)
    right = min(scene_image.width, right)
    bottom = min(scene_image.height, bottom)
    panel_width = right - left
    panel_height = bottom - top
    if panel_width <= 1 or panel_height <= 1:
        return scene_image

    blur_radius = max(2, radius)
    padding = blur_radius * 2
    expanded_left = max(0, left - padding)
    expanded_top = max(0, top - padding)
    expanded_right = min(scene_image.width, right + padding)
    expanded_bottom = min(scene_image.height, bottom + padding)
    expanded_crop = scene_image.crop(
        (expanded_left, expanded_top, expanded_right, expanded_bottom)
    )
    crop_width, crop_height = expanded_crop.size
    if panel_width >= 800 and panel_height >= 300:
        reduced_size = (max(1, crop_width // 2), max(1, crop_height // 2))
        reduced_crop = expanded_crop.resize(
            reduced_size,
            Image.Resampling.BILINEAR,
        )
        blurred_crop = reduced_crop.filter(
            ImageFilter.GaussianBlur(max(1, blur_radius // 2))
        ).resize((crop_width, crop_height), Image.Resampling.BILINEAR)
    else:
        blurred_crop = expanded_crop.filter(
            ImageFilter.GaussianBlur(blur_radius)
        )
    inner_offset_x = left - expanded_left
    inner_offset_y = top - expanded_top
    blurred_panel = blurred_crop.crop(
        (
            inner_offset_x,
            inner_offset_y,
            inner_offset_x + panel_width,
            inner_offset_y + panel_height,
        )
    )
    panel_mask = create_rounded_rectangle_mask(
        panel_width,
        panel_height,
        mask_radius,
    )
    scene_image.paste(blurred_panel, (left, top), panel_mask)
    return scene_image


def composite_rounded_panel_onto(
    base_image: Image.Image,
    bounds: Tuple[int, int, int, int],
    radius: int,
    fill_hex: str,
    fill_alpha: int,
    outline_hex: Optional[str] = None,
    outline_alpha: int = 0,
    outline_width: int = 1,
    supersample: int = 1,
) -> Image.Image:
    left, top, right, bottom = [int(round(value)) for value in bounds]
    panel_width = max(1, right - left)
    panel_height = max(1, bottom - top)
    panel_image = create_rounded_panel_image(
        panel_width,
        panel_height,
        radius,
        fill_hex,
        outline_hex,
        outline_width=outline_width,
        fill_alpha=fill_alpha,
        outline_alpha=outline_alpha,
        supersample=supersample,
    )
    base_image.alpha_composite(panel_image, (left, top))
    return base_image


def compose_profile_five_background_image(
    image_width: int,
    image_height: int,
    panel_bounds: Tuple[int, int, int, int],
    scale: float = 1.0,
    card_bounds_list: Sequence[Tuple[int, int, int, int]] = (),
    row_bounds_list: Sequence[Tuple[int, int, int, int]] = (),
    panel_supersample: int = 2,
) -> Image.Image:
    base_layer = Image.new(
        "RGBA",
        (image_width, image_height),
        hex_color_to_rgba(COLOR_PROFILE_5["background"]),
    )
    gradient_layer = create_profile_five_gradient_layer(image_width, image_height)
    fade_mask = create_vertical_fade_mask(
        image_width,
        image_height,
        int(round(150 * scale)),
        min(image_height, int(round(390 * scale))),
    )
    scene_image = Image.composite(gradient_layer, base_layer, fade_mask)
    scene_image = Image.alpha_composite(
        scene_image,
        create_soft_glow_layer(image_width, image_height, scale),
    )
    scene_image = Image.alpha_composite(
        scene_image,
        create_blurred_backdrop_detail_layer(image_width, image_height, scale),
    )
    scene_image = Image.alpha_composite(
        scene_image,
        create_glass_shadow_layer(image_width, image_height, panel_bounds, scale),
    )

    glass_radius = scale_layout_px(28, scale)
    scene_image = apply_frosted_glass_blur(
        scene_image,
        panel_bounds,
        max(4, int(round(14 * scale))),
        glass_radius,
    )

    scene_image = composite_rounded_panel_onto(
        scene_image,
        panel_bounds,
        glass_radius,
        COLOR_PROFILE_5["surface"],
        96,
        COLOR_PROFILE_5["foreground"],
        72,
        max(1, int(round(2 * scale))),
        supersample=panel_supersample,
    )

    if card_bounds_list:
        scene_image = Image.alpha_composite(
            scene_image,
            create_card_shadow_layer(
                image_width,
                image_height,
                card_bounds_list,
                scale,
            ),
        )
        for card_bounds in card_bounds_list:
            scene_image = composite_rounded_panel_onto(
                scene_image,
                card_bounds,
                scale_layout_px(18, scale),
                COLOR_PROFILE_5["surface_deep"],
                138,
                COLOR_PROFILE_5["surface_alt"],
                145,
                max(1, int(round(scale))),
                supersample=panel_supersample,
            )

    for row_bounds in row_bounds_list:
        scene_image = composite_rounded_panel_onto(
            scene_image,
            row_bounds,
            scale_layout_px(14, scale),
            COLOR_PROFILE_5["surface"],
            106,
            COLOR_PROFILE_5["surface_alt"],
            118,
            max(1, int(round(scale))),
            supersample=panel_supersample,
        )

    return scene_image

