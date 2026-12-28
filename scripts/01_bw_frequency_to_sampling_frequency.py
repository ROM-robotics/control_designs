# -*- coding: utf-8 -*-
"""Tkinter GUI: motor bandwidth -> sampling frequency recommendation.

Design:
- Color profile 5 palette (blue gradient + translucent center panel)
- Bundled Noto Sans Myanmar shaped with RAQM for correct Myanmar text
- Equations rendered as LaTeX (matplotlib mathtext) images
"""

from __future__ import annotations

import io
import math
import warnings
from functools import lru_cache
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import tkinter as tk

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageTk

warnings.filterwarnings("ignore", message="Unable to import Axes3D")

import matplotlib

matplotlib.use("Agg")
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure


# ======================= Color profile 5 =======================

COLOR_PROFILE_5: Dict[str, str] = {
    "background": "#1B2841",
    "background_gradient_start": "#0E1F40",
    "background_gradient_end": "#0A4998",
    "surface": "#3C4557",
    "surface_alt": "#4F5A6C",
    "surface_deep": "#2B384D",
    "table_header": "#265180",
    "foreground": "#F4F8FC",
    "foreground_muted": "#AFC0D6",
    "accent_yellow": "#F8F506",
    "button_primary": "#FC5B18",
    "button_primary_foreground": "#FFFFFF",
    "button_secondary": "#15427F",
    "button_secondary_foreground": "#FFFFFF",
    "button_primary_hover": "#E65115",
    "button_primary_pressed": "#CC4612",
    "button_secondary_hover": "#1B4D91",
}


# ======================= Layout constants =======================

WINDOW_WIDTH = 1180
WINDOW_HEIGHT = 760
DIALOG_WIDTH = 980
DIALOG_HEIGHT = 680

GLASS_PANEL_BOUNDS = (60, 184, 1120, 694)
INPUT_CARD_BOUNDS = (92, 244, 464, 670)
RESULTS_CARD_BOUNDS = (488, 244, 1088, 670)

PIPELINE_TAB_WIDTH = 256
PIPELINE_TAB_HEIGHT = 60
PIPELINE_TAB_GAP = 12
PIPELINE_TAB_Y = 124

SCRIPT_DIRECTORY = Path(__file__).resolve().parent
BUNDLED_MYANMAR_FONT_PATH = (
    SCRIPT_DIRECTORY / "assets" / "fonts" / "NotoSansMyanmar-Variable.ttf"
)

SYMBOL_FONT_REGULAR_CANDIDATES = [
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
]
SYMBOL_FONT_BOLD_CANDIDATES = [
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
]
PADAUK_REGULAR_CANDIDATES = [
    Path("/usr/share/fonts/truetype/padauk/Padauk-Regular.ttf"),
    Path("/usr/share/fonts/truetype/padauk/Padauk.ttf"),
]
PADAUK_BOLD_CANDIDATES = [
    Path("/usr/share/fonts/truetype/padauk/Padauk-Bold.ttf"),
]


# ======================= Checklist dialog text =======================

FIRST_ORDER_CHECKLIST_SECTIONS: List[Tuple[str, List[str]]] = [
    (
        "၁။ First-order Model ကိုက်ညီမှုရှိမရှိ အရင်စစ်ပါ",
        [
            "• Step Response သည် Monotonic ဖြစ်ပြီး Overshoot/Oscillation မရှိရပါ။",
            "• Sensor/Encoder Noise နည်းပြီး Dead Time သေးငယ်ရပါမည်။",
            "• .ino က နည်းလမ်းနှစ်ခုနဲ့ တွက်ပြီး နှိုင်းယှဉ်ထားသည် —",
            "    τ = (t63 − t10) / 0.89464",
            "    τ = tr / 2.1972   (where tr = t90 − t10)",
            "• နှစ်ခုကွာခြားမှု 20% ထက်ကြီးရင် WARNING: Estimates differ by >20% ထွက်လာမည်ဖြစ်ပြီး Response က First-order မဟုတ်နိုင်ပါ။ ထိုအခါ Sine Sweep/System Identification ကို သုံးရမည်။",
            "• ဤ Test သည် Motor Velocity Response (Open-loop) ရဲ့ τm ကို တိုင်းတာခြင်းဖြစ်သည်။ Position Control ရဲ့ τ မဟုတ်ပါ။ Inductance/Current Loop သက်ရောက်မှု များနေရင် First-order ခန့်မှန်းချက် မတိကျနိုင်ပါ။",
        ],
    ),
    (
        "၂။ Step Test ပြုလုပ်ရမည့် အခြေအနေများ",
        [
            "• Motor ကို ရပ်နားထားသည့် အခြေအနေမှ စတင်ပါ။ .ino က Motor ရပ်ပြီး 1 s စောင့်သည်။",
            "• Baseline အချိန် 100 ms အတွင်း Noise နှင့် Zero Offset ကို တိုင်းပြီး နုတ်ရမည်။",
            "• STEP_DUTY သည် လုံလောက်စွာသေးငယ် ပြီး Linearity ထဲမှာရှိရမည် — Saturation၊ Max Speed၊ Current Limit နှင့် အပူမတက်အောင် ထိန်းပါ။ ဒါပေမဲ့ Static Friction/Deadband ကို ကျော်နိုင်လောက်အောင်လည်း ရှိရမည်။",
            "• Step Amplitude သည် Noise ထက် သိသာကြီးရမည် — .ino က stepAmp > 5 × noiseStd စစ်ပေးသည်။",
            "• Test အချိန်သည် အနည်းဆုံး 5τ (ပိုကောင်းလျှင် 10τ) ဖြစ်ရမည်။ .ino ရဲ့ 600 ms သည် τ ≈ 120 ms အထိသာ လုံလောက်သည်။ နောက်ဆုံး 10% မှာ Steady State မရောက်သေးရင် Warning ထွက်သည်။",
            "• Load၊ Battery Voltage နှင့် Temperature ပြောင်းလဲလျှင် τ ပြောင်းနိုင်သဖြင့် အမှန်တကယ် အသုံးပြုမည့် Load အခြေအနေနှင့် အနည်းဆုံး 3–5 ကြိမ် ထပ်စမ်းပါ။",
        ],
    ),
    (
        "၃။ Sampling နှင့် Data Logging စည်းမျဉ်းများ",
        [
            "• Sampling Frequency သည် Bandwidth ထက် 10–20 ဆ မြန်ရမည် — Ts ≤ τ/10 (ပိုကောင်းလျှင် τ/20)။",
            "• .ino တွင် SAMPLE_PERIOD_US = 2000 ဖြစ်သဖြင့် 500 Hz ဖြစ်ပြီး τ = 50 ms အတွက် 25 Sample/τ ရသည်။ τ သေးငယ်ရင် SAMPLE_PERIOD_US ကို လျှော့ပါ။",
            "• t10 မှ t90 အတွင်း Sample အနည်းဆုံး 5–10 ခု ရှိရမည်။",
            "• Sampling Loop အတွင်း Serial.print() မလုပ်ပါနှင့် — .ino က Motor ရပ်ပြီးမှ CSV ထုတ်သဖြင့် Timing Jitter မဖြစ်စေပါ။",
            "• Encoder Velocity ကို Sample တစ်ခုစီ၏ အလယ်အချိန် (i + 0.5) × Ts နဲ့ Timestamp လုပ်ပြီး Crossing Time များကို Linear Interpolation နဲ့ ရှာရမည်။",
            "• Encoder Quantization ကြောင့် Staircase Noise များနိုင်သည်။ ထို့ကြောင့် Heavy Low-pass Filter မထည့်သင့်ပါ — Filter က Lag ထပ်တိုးပြီး τ ကို ကြီးသွားစေနိုင်သည်။",
            "• Velocity Scale (counts/s သို့မဟုတ် rad/s) သည် τ ကို မသက်ရောက်ပါ — Normalized Response (v − baseline) / (v_final − baseline) ကိုသာ သုံးသည်။",
        ],
    ),
    (
        "၄။ τ တွက်ချက်ရာတွင် သတိထားရမည့်အချက်များ",
        [
            "First-order step response y(t) = 1 − e^(−t/τ) အတွက် —",
            "    t10 = −τ ln(0.9) = 0.10536τ",
            "    t63.2 = τ",
            "    t90 = −τ ln(0.1) = 2.3026τ",
            "    tr = t90 − t10 = 2.1972τ",
            "    t63 − t10 = 0.89464τ",
            "",
            "ထို့ကြောင့် —",
            "• Dead Time L ပါနေလျှင် t63 တစ်ခုတည်းကနေ τ = t63 လို့ တိုက်ရိုက်မယူပါနှင့်။ Difference ဖြစ်သော t63 − t10 သို့မဟုတ် t90 − t10 ကို သုံးပါ — Dead Time ပျောက်သွားမည်။",
            "• Crossing အတွက် 0.63 မဟုတ်ဘဲ 0.632 ကို သုံးပါ။",
            "• τ ကို s သို့ ပြောင်းပြီးမှ f_BW = 1 / (2πτ) တွက်ပါ။",
            "• f_BW ≈ 0.35 / tr နှင့် f_BW = 1 / (2πτ) နှစ်ခုကို နှိုင်းယှဉ်ပါ။ ကွာလွန်းရင် Model မကိုက်ညီကြောင်း သိရမည်။",
            "• ရလဒ်သည် Open-loop Plant Bandwidth သာဖြစ်သည်။ Closed-loop Bandwidth ကို Controller ဖွင့်ပြီး Sine Sweep နဲ့ သီးခြားတိုင်းရမည်။",
            "• Response မှာ Overshoot ရှိရင် (Underdamped Second-order) ωn နှင့် ζ ကို Identify လုပ်ရမည်ဖြစ်ပြီး τ တစ်ခုတည်းနဲ့ မလုံလောက်ပါ။",
        ],
    ),
]

PIPELINE_TAB_SPECS = [
    (
        "MCU",
        "Motor Loop",
        "Motor PWM · Encoder feedback · 100 Hz loop example",
    ),
    (
        "UART / USB",
        "Serial Link",
        "Serial command link · 115200 baud example",
    ),
    (
        "ROS 2 Control",
        "Motion Command",
        "Motion controller · trajectory / velocity command",
    ),
    (
        "Navigation",
        "Path Planning",
        "Path planning · 5–20 Hz example",
    ),
]

FORMULA_MOTOR_BANDWIDTH = r"f_{BW} = \frac{1}{2\pi\tau}"
FORMULA_SAMPLING_FREQUENCY = (
    r"f_s = (10 \sim 20)\,f_{BW}, \quad T_s = \frac{1}{f_s}"
)
FORMULA_DEBUG_LOG = r"f_{\mathrm{log}} \approx 20\,f_{BW}"

PLACEHOLDER_RESULT_ROWS = [
    {
        "title": "MOTOR BANDWIDTH FREQUENCY",
        "value": "— Hz",
        "detail": "Open-loop velocity plant",
        "formula": FORMULA_MOTOR_BANDWIDTH,
        "accent": "accent_yellow",
    },
    {
        "title": "SUGGESTED SAMPLING FREQUENCY",
        "value": "— Hz",
        "detail": "Recommended 20× · Range 10×–20× f_BW",
        "formula": FORMULA_SAMPLING_FREQUENCY,
        "accent": "button_primary",
    },
    {
        "title": "DEBUG LOG FREQUENCY",
        "value": "— Hz",
        "detail": "Recommended 20× f_BW · Min 10× · High-res 50×",
        "formula": FORMULA_DEBUG_LOG,
        "accent": "foreground_muted",
    },
]


# ======================= Generic PIL/font helpers =======================


def find_first_existing_path(candidate_paths: Sequence[Path]) -> Optional[Path]:
    for candidate_path in candidate_paths:
        if candidate_path.exists():
            return candidate_path
    return None


def hex_color_to_rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    cleaned_hex = hex_color.lstrip("#")
    red, green, blue = (
        int(cleaned_hex[index : index + 2], 16) for index in (0, 2, 4)
    )
    return (red, green, blue, alpha)


def blend_two_rgb_colors(
    start_rgb: Tuple[int, int, int],
    end_rgb: Tuple[int, int, int],
    ratio: float,
) -> Tuple[int, int, int]:
    clamped_ratio = max(0.0, min(1.0, ratio))
    return tuple(
        int(round(start + (end - start) * clamped_ratio))
        for start, end in zip(start_rgb, end_rgb)
    )


@lru_cache(maxsize=64)
def load_primary_myanmar_font(size_px: int, weight: str) -> ImageFont.FreeTypeFont:
    bundled_path = BUNDLED_MYANMAR_FONT_PATH
    if bundled_path.exists():
        font = ImageFont.truetype(
            str(bundled_path),
            size_px,
            layout_engine=ImageFont.Layout.RAQM,
        )
        try:
            font.set_variation_by_axes([700 if weight == "bold" else 400, 100])
        except (OSError, ValueError):
            pass
        return font

    font_path = find_first_existing_path(
        PADAUK_BOLD_CANDIDATES if weight == "bold" else PADAUK_REGULAR_CANDIDATES
    )
    if font_path is None:
        font_path = find_first_existing_path(PADAUK_REGULAR_CANDIDATES)
    if font_path is None:
        return ImageFont.load_default()
    return ImageFont.truetype(
        str(font_path),
        size_px,
        layout_engine=ImageFont.Layout.RAQM,
    )


@lru_cache(maxsize=64)
def load_symbol_fallback_font(size_px: int, weight: str) -> ImageFont.FreeTypeFont:
    font_path = find_first_existing_path(
        SYMBOL_FONT_BOLD_CANDIDATES if weight == "bold" else SYMBOL_FONT_REGULAR_CANDIDATES
    )
    if font_path is None:
        return load_primary_myanmar_font(size_px, weight)
    return ImageFont.truetype(str(font_path), size_px)


def is_myanmar_font_character(character: str) -> bool:
    codepoint = ord(character)
    if 0x1000 <= codepoint <= 0x109F:
        return True
    if 0xAA60 <= codepoint <= 0xAA7F:
        return True
    if 0xA9E0 <= codepoint <= 0xA9FF:
        return True
    if 0x200B <= codepoint <= 0x200D:
        return True
    return False


def split_text_into_font_runs(text: str) -> List[Tuple[str, bool]]:
    runs: List[Tuple[str, bool]] = []
    current_run = ""
    current_is_myanmar = True
    for character in text:
        character_is_myanmar = is_myanmar_font_character(character)
        if current_run and character_is_myanmar != current_is_myanmar:
            runs.append((current_run, current_is_myanmar))
            current_run = character
        else:
            current_run += character
        current_is_myanmar = character_is_myanmar
    if current_run:
        runs.append((current_run, current_is_myanmar))
    return runs


def get_pil_font_for_text_run(
    is_myanmar_text: bool,
    size_px: int,
    weight: str,
) -> ImageFont.FreeTypeFont:
    if is_myanmar_text:
        return load_primary_myanmar_font(size_px, weight)
    return load_symbol_fallback_font(size_px, weight)


_MEASUREMENT_DRAWER = ImageDraw.Draw(Image.new("RGBA", (1, 1)))


def measure_mixed_text_width(text: str, size_px: int, weight: str) -> float:
    total_width = 0.0
    for run_text, is_myanmar in split_text_into_font_runs(text):
        font = get_pil_font_for_text_run(is_myanmar, size_px, weight)
        total_width += _MEASUREMENT_DRAWER.textlength(run_text, font=font)
    return total_width


def draw_mixed_text_on_drawer(
    drawer: ImageDraw.ImageDraw,
    x_position: float,
    baseline_y: float,
    text: str,
    size_px: int,
    weight: str,
    fill_color: Tuple[int, int, int, int],
) -> float:
    pen_x = x_position
    for run_text, is_myanmar in split_text_into_font_runs(text):
        font = get_pil_font_for_text_run(is_myanmar, size_px, weight)
        drawer.text(
            (pen_x, baseline_y),
            run_text,
            font=font,
            fill=fill_color,
            anchor="ls",
        )
        pen_x += drawer.textlength(run_text, font=font)
    return pen_x


def wrap_text_to_max_width_px(
    text: str,
    size_px: int,
    weight: str,
    max_width_px: Optional[float],
) -> List[str]:
    if max_width_px is None:
        return text.split("\n")

    wrapped_lines: List[str] = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            wrapped_lines.append("")
            continue
        words = paragraph.split(" ")
        current_line = ""
        for word in words:
            candidate_line = word if not current_line else f"{current_line} {word}"
            if measure_mixed_text_width(candidate_line, size_px, weight) <= max_width_px:
                current_line = candidate_line
                continue
            if current_line:
                wrapped_lines.append(current_line)
                current_line = ""
            if measure_mixed_text_width(word, size_px, weight) <= max_width_px:
                current_line = word
                continue
            piece = ""
            for character in word:
                test_piece = piece + character
                if piece and measure_mixed_text_width(test_piece, size_px, weight) > max_width_px:
                    wrapped_lines.append(piece)
                    piece = character
                else:
                    piece = test_piece
            current_line = piece
        if current_line:
            wrapped_lines.append(current_line)
    return wrapped_lines or [""]


def get_mixed_line_vertical_metrics(
    line_text: str,
    size_px: int,
    weight: str,
) -> Tuple[int, int]:
    ascent = 0
    descent = 0
    for _run_text, is_myanmar in split_text_into_font_runs(line_text):
        font = get_pil_font_for_text_run(is_myanmar, size_px, weight)
        run_ascent, run_descent = font.getmetrics()
        ascent = max(ascent, run_ascent)
        descent = max(descent, run_descent)
    if ascent == 0:
        fallback_ascent, fallback_descent = load_symbol_fallback_font(size_px, weight).getmetrics()
        return fallback_ascent, fallback_descent
    return ascent, descent


def render_mixed_text_image(
    text: str,
    size_px: int,
    color_hex: str,
    weight: str = "regular",
    max_width_px: Optional[float] = None,
    align: str = "left",
    line_height_factor: float = 1.5,
) -> Image.Image:
    if not text:
        return Image.new("RGBA", (1, 1), (0, 0, 0, 0))

    lines = wrap_text_to_max_width_px(text, size_px, weight, max_width_px)
    line_widths = [measure_mixed_text_width(line, size_px, weight) for line in lines]
    line_metrics: List[Tuple[int, int, int]] = []
    for line_text in lines:
        ascent, descent = get_mixed_line_vertical_metrics(line_text, size_px, weight)
        line_height_px = max(
            int(round(size_px * line_height_factor)),
            ascent + descent + 2,
        )
        line_metrics.append((ascent, descent, line_height_px))

    image_width = max(1, int(math.ceil(max(line_widths, default=1.0))))
    image_height = max(1, sum(metric[2] for metric in line_metrics))
    text_image = Image.new("RGBA", (image_width, image_height), (0, 0, 0, 0))
    drawer = ImageDraw.Draw(text_image)
    fill_color = hex_color_to_rgba(color_hex)

    cursor_y = 0
    for line_text, line_width, (ascent, descent, line_height_px) in zip(
        lines,
        line_widths,
        line_metrics,
    ):
        if align == "center":
            x_position = (image_width - line_width) / 2.0
        elif align == "right":
            x_position = image_width - line_width
        else:
            x_position = 0.0
        baseline_y = (
            cursor_y
            + (line_height_px - (ascent + descent)) / 2.0
            + ascent
        )
        draw_mixed_text_on_drawer(
            drawer,
            x_position,
            baseline_y,
            line_text,
            size_px,
            weight,
            fill_color,
        )
        cursor_y += line_height_px
    return text_image


MIXED_TEXT_PHOTO_CACHE: Dict[Tuple[object, ...], ImageTk.PhotoImage] = {}
LATEX_BASE_IMAGE_CACHE: Dict[Tuple[str, str], Image.Image] = {}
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


# ======================= LaTeX equation rendering =======================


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


# ======================= Rounded panels and buttons =======================


def create_rounded_panel_image(
    width: int,
    height: int,
    radius: int,
    fill_hex: str,
    outline_hex: Optional[str],
    outline_width: int = 1,
    supersample: int = 2,
) -> Image.Image:
    scaled_width = width * supersample
    scaled_height = height * supersample
    panel_image = Image.new("RGBA", (scaled_width, scaled_height), (0, 0, 0, 0))
    drawer = ImageDraw.Draw(panel_image)
    drawer.rounded_rectangle(
        [0, 0, scaled_width - 1, scaled_height - 1],
        radius=radius * supersample,
        fill=hex_color_to_rgba(fill_hex),
        outline=hex_color_to_rgba(outline_hex) if outline_hex else None,
        width=outline_width * supersample if outline_hex else 0,
    )
    return panel_image.resize((width, height), Image.Resampling.LANCZOS)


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


# ======================= Background composition =======================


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


def create_soft_glow_layer(image_width: int, image_height: int) -> Image.Image:
    glow_layer = Image.new("RGBA", (image_width, image_height), (0, 0, 0, 0))
    glow_drawer = ImageDraw.Draw(glow_layer)
    glow_drawer.ellipse([-180, -260, 520, 360], fill=(10, 73, 152, 150))
    glow_drawer.ellipse(
        [image_width - 520, -160, image_width + 220, 420],
        fill=(21, 66, 127, 145),
    )
    glow_drawer.ellipse(
        [image_width * 0.40, 280, image_width * 0.80, 800],
        fill=(10, 73, 152, 120),
    )
    glow_drawer.ellipse(
        [image_width * 0.66, 390, image_width * 0.84, 640],
        fill=(248, 245, 6, 18),
    )
    return glow_layer.filter(ImageFilter.GaussianBlur(72))


def create_glass_panel_layers(
    image_width: int,
    image_height: int,
    panel_bounds: Tuple[int, int, int, int],
) -> Tuple[Image.Image, Image.Image]:
    left, top, right, bottom = panel_bounds
    shadow_layer = Image.new("RGBA", (image_width, image_height), (0, 0, 0, 0))
    shadow_drawer = ImageDraw.Draw(shadow_layer)
    shadow_drawer.rounded_rectangle(
        [left + 8, top + 14, right + 8, bottom + 18],
        radius=30,
        fill=(0, 0, 0, 125),
    )
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(20))

    glass_layer = Image.new("RGBA", (image_width, image_height), (0, 0, 0, 0))
    glass_drawer = ImageDraw.Draw(glass_layer)
    glass_drawer.rounded_rectangle(
        [left, top, right, bottom],
        radius=28,
        fill=(60, 69, 87, 108),
        outline=(244, 248, 252, 58),
        width=2,
    )
    glass_drawer.rounded_rectangle(
        [left + 12, top + 10, right - 12, top + 94],
        radius=22,
        fill=(244, 248, 252, 10),
    )
    return shadow_layer, glass_layer


def create_card_shadow_layer(
    image_width: int,
    image_height: int,
    card_bounds_list: Sequence[Tuple[int, int, int, int]],
) -> Image.Image:
    shadow_layer = Image.new("RGBA", (image_width, image_height), (0, 0, 0, 0))
    drawer = ImageDraw.Draw(shadow_layer)
    for left, top, right, bottom in card_bounds_list:
        drawer.rounded_rectangle(
            [left + 5, top + 8, right + 5, bottom + 10],
            radius=20,
            fill=(0, 0, 0, 95),
        )
    return shadow_layer.filter(ImageFilter.GaussianBlur(14))


def create_profile_five_background_photo(
    image_width: int,
    image_height: int,
    panel_bounds: Tuple[int, int, int, int],
    card_shadow_bounds: Sequence[Tuple[int, int, int, int]] = (),
) -> ImageTk.PhotoImage:
    base_layer = Image.new(
        "RGBA",
        (image_width, image_height),
        hex_color_to_rgba(COLOR_PROFILE_5["background"]),
    )
    gradient_layer = create_profile_five_gradient_layer(image_width, image_height)
    fade_mask = create_vertical_fade_mask(image_width, image_height, 150, 390)
    composed_background = Image.composite(gradient_layer, base_layer, fade_mask)
    composed_background = Image.alpha_composite(
        composed_background,
        create_soft_glow_layer(image_width, image_height),
    )
    glass_shadow_layer, glass_layer = create_glass_panel_layers(
        image_width,
        image_height,
        panel_bounds,
    )
    composed_background = Image.alpha_composite(composed_background, glass_shadow_layer)
    composed_background = Image.alpha_composite(composed_background, glass_layer)
    if card_shadow_bounds:
        composed_background = Image.alpha_composite(
            composed_background,
            create_card_shadow_layer(image_width, image_height, card_shadow_bounds),
        )
    return ImageTk.PhotoImage(composed_background)


# ======================= Calculation helpers =======================


def calculate_motor_bandwidth_hz_from_tau_ms(tau_ms: float) -> float:
    tau_seconds = tau_ms / 1000.0
    return 1.0 / (2.0 * math.pi * tau_seconds)


def calculate_sampling_frequency_range_hz(bandwidth_hz: float) -> Tuple[float, float]:
    return 10.0 * bandwidth_hz, 20.0 * bandwidth_hz


def calculate_debug_log_frequency_targets_hz(
    bandwidth_hz: float,
) -> Tuple[float, float, float]:
    minimum_log_hz = 10.0 * bandwidth_hz
    recommended_log_hz = 20.0 * bandwidth_hz
    high_resolution_log_hz = 50.0 * bandwidth_hz
    return minimum_log_hz, recommended_log_hz, high_resolution_log_hz


def calculate_period_ms_from_frequency_hz(frequency_hz: float) -> float:
    return 1000.0 / frequency_hz


def parse_tau_ms_input(raw_text: str) -> float:
    cleaned_text = raw_text.strip().replace(",", "")
    if not cleaned_text:
        raise ValueError("")
    try:
        tau_ms = float(cleaned_text)
    except ValueError as parse_error:
        raise ValueError("τ ကို နံပါတ်ဖြင့်သာ ထည့်ပါ (ဥပမာ 50)။") from parse_error
    if not math.isfinite(tau_ms):
        raise ValueError("τ ကို သုညထက်ကြီးသော နံပါတ်ဖြင့် ထည့်ပါ။")
    if tau_ms <= 0.0:
        raise ValueError("τ သည် သုညထက်ကြီးရမည်။")
    return tau_ms


def format_frequency_hz(frequency_hz: float) -> str:
    if frequency_hz >= 1000.0:
        return f"{frequency_hz:,.1f} Hz"
    if frequency_hz >= 100.0:
        return f"{frequency_hz:.1f} Hz"
    if frequency_hz >= 10.0:
        return f"{frequency_hz:.2f} Hz"
    return f"{frequency_hz:.3f} Hz"


def format_period_ms(period_ms: float) -> str:
    if period_ms >= 100.0:
        return f"{period_ms:.1f} ms"
    if period_ms >= 1.0:
        return f"{period_ms:.2f} ms"
    return f"{period_ms:.3f} ms"


# ======================= Window/tab helpers =======================


def center_window_on_screen(window: tk.Misc, width: int, height: int) -> None:
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    left_position = max(0, (screen_width - width) // 2)
    top_position = max(0, (screen_height - height) // 2)
    window.geometry(f"{width}x{height}+{left_position}+{top_position}")


def center_toplevel_over_parent(
    dialog_window: tk.Toplevel,
    parent_window: tk.Misc,
    width: int,
    height: int,
) -> None:
    parent_window.update_idletasks()
    parent_x = parent_window.winfo_rootx()
    parent_y = parent_window.winfo_rooty()
    parent_width = parent_window.winfo_width()
    parent_height = parent_window.winfo_height()
    left_position = max(0, parent_x + (parent_width - width) // 2)
    top_position = max(0, parent_y + (parent_height - height) // 2)
    dialog_window.geometry(f"{width}x{height}+{left_position}+{top_position}")


def configure_main_window(root_window: tk.Tk) -> None:
    root_window.title("Bandwidth → Sampling Frequency Calculator")
    root_window.configure(bg=COLOR_PROFILE_5["background"])
    root_window.resizable(False, False)
    center_window_on_screen(root_window, WINDOW_WIDTH, WINDOW_HEIGHT)


# ======================= PIL-rendered tab bar =======================


def create_top_rounded_tab_image(
    width: int,
    height: int,
    title_text: str,
    subtitle_text: str,
    is_active: bool,
) -> ImageTk.PhotoImage:
    cache_key = ("tab", width, height, title_text, subtitle_text, is_active)
    cached_photo = MIXED_TEXT_PHOTO_CACHE.get(cache_key)
    if cached_photo is not None:
        return cached_photo

    supersample = 2
    tab_radius = 12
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
        width=2 * supersample,
    )
    tab_image = tab_image.resize((width, height), Image.Resampling.LANCZOS)

    title_image = render_mixed_text_image(
        title_text,
        16,
        title_hex,
        weight="bold",
        align="center",
    )
    subtitle_image = render_mixed_text_image(
        subtitle_text,
        11,
        subtitle_hex,
        weight="regular",
        align="center",
    )
    tab_image.alpha_composite(
        title_image,
        ((width - title_image.width) // 2, 12),
    )
    tab_image.alpha_composite(
        subtitle_image,
        ((width - subtitle_image.width) // 2, 36),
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
    active_tab_index: int,
) -> None:
    canvas_widget.delete("pipeline_tabs")
    total_tabs_width = (
        len(PIPELINE_TAB_SPECS) * PIPELINE_TAB_WIDTH
        + (len(PIPELINE_TAB_SPECS) - 1) * PIPELINE_TAB_GAP
    )
    start_x_position = (WINDOW_WIDTH - total_tabs_width) / 2

    for tab_index, (tab_title, tab_subtitle, _description) in enumerate(PIPELINE_TAB_SPECS):
        tab_x = int(start_x_position + tab_index * (PIPELINE_TAB_WIDTH + PIPELINE_TAB_GAP))
        tab_tag_name = f"pipeline_tab_{tab_index}"
        tab_photo = create_top_rounded_tab_image(
            PIPELINE_TAB_WIDTH,
            PIPELINE_TAB_HEIGHT,
            tab_title,
            tab_subtitle,
            tab_index == active_tab_index,
        )
        canvas_widget.create_image(
            tab_x,
            PIPELINE_TAB_Y,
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
            (active_title, COLOR_PROFILE_5["accent_yellow"], 13, "bold"),
            ("   —   ", COLOR_PROFILE_5["foreground_muted"], 13, "regular"),
            (active_description, COLOR_PROFILE_5["foreground_muted"], 13, "regular"),
        ],
        center_x=WINDOW_WIDTH / 2,
        center_y=214,
        item_tags=("pipeline_tabs",),
    )


def handle_pipeline_tab_click(canvas_widget: tk.Canvas, tab_index: int) -> None:
    canvas_widget.pipeline_active_tab_index = tab_index
    draw_pipeline_tab_bar_on_canvas(canvas_widget, tab_index)


# ======================= Main header/footer =======================


def draw_main_header_on_canvas(canvas_widget: tk.Canvas) -> None:
    place_mixed_text_on_canvas(
        canvas_widget,
        "Bandwidth → Sampling Frequency Calculator",
        64,
        28,
        26,
        COLOR_PROFILE_5["foreground"],
        weight="bold",
    )
    place_mixed_text_on_canvas(
        canvas_widget,
        "Motor Time Constant τ မှ Open-loop Bandwidth နှင့် Sampling Frequency အကြံပြုချက်",
        64,
        68,
        14,
        COLOR_PROFILE_5["foreground_muted"],
    )



def draw_footer_on_canvas(canvas_widget: tk.Canvas) -> None:
    place_mixed_text_on_canvas(
        canvas_widget,
        "Open-loop First-order Motor Velocity Model အတွက် အကြံပြုတွက်ချက်မှု",
        WINDOW_WIDTH / 2,
        722,
        13,
        COLOR_PROFILE_5["foreground_muted"],
        anchor="center",
        align="center",
    )


# ======================= Main input card =======================


def create_borderless_tau_entry(
    canvas_widget: tk.Canvas,
    tau_variable: tk.StringVar,
    x_position: int,
    y_position: int,
    width: int,
    height: int,
    background_hex: str,
    foreground_hex: str,
    insert_hex: str,
) -> tk.Entry:
    entry_widget = tk.Entry(
        canvas_widget,
        textvariable=tau_variable,
        font=("DejaVu Sans", 17, "bold"),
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
    on_calculate_requested: Callable[[], None],
    on_checklist_requested: Callable[[], None],
) -> Dict[str, object]:
    card_left, card_top, card_right, card_bottom = INPUT_CARD_BOUNDS
    padding_x = 26
    content_left = card_left + padding_x
    content_width = card_right - card_left - 2 * padding_x
    cursor_y = card_top + 20

    place_mixed_text_on_canvas(
        canvas_widget,
        "INPUT",
        content_left,
        cursor_y,
        11,
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
    )
    cursor_y += 22
    place_mixed_text_on_canvas(
        canvas_widget,
        "Motor Time Constant  τ",
        content_left,
        cursor_y,
        24,
        COLOR_PROFILE_5["foreground"],
        weight="bold",
    )
    cursor_y += 43
    description_photo = place_mixed_text_on_canvas(
        canvas_widget,
        "First-order plant အတွက် τ (ms) ကို ထည့်ပါ။",
        content_left,
        cursor_y,
        13,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=content_width,
        line_height_factor=1.55,
    )
    cursor_y += _get_canvas_image_height(canvas_widget, description_photo) + 18

    input_box_x = content_left
    input_box_y = cursor_y
    input_box_width = content_width
    input_box_height = 54
    input_box_fill = COLOR_PROFILE_5["background"]
    normal_outline_photo = get_rounded_panel_photo(
        input_box_width,
        input_box_height,
        12,
        input_box_fill,
        COLOR_PROFILE_5["surface_alt"],
    )
    focus_outline_photo = get_rounded_panel_photo(
        input_box_width,
        input_box_height,
        12,
        input_box_fill,
        COLOR_PROFILE_5["accent_yellow"],
        2,
    )
    input_box_item = canvas_widget.create_image(
        input_box_x,
        input_box_y,
        image=normal_outline_photo,
        anchor="nw",
    )

    box_center_y = input_box_y + input_box_height / 2.0
    place_mixed_text_on_canvas(
        canvas_widget,
        "τ =",
        input_box_x + 18,
        box_center_y,
        21,
        COLOR_PROFILE_5["accent_yellow"],
        weight="bold",
        anchor="w",
    )
    tau_variable = tk.StringVar()
    tau_entry = create_borderless_tau_entry(
        canvas_widget,
        tau_variable,
        input_box_x + 66,
        box_center_y,
        176,
        34,
        input_box_fill,
        COLOR_PROFILE_5["foreground"],
        COLOR_PROFILE_5["accent_yellow"],
    )
    place_mixed_text_on_canvas(
        canvas_widget,
        "ms",
        input_box_x + input_box_width - 20,
        box_center_y,
        15,
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
        anchor="e",
    )

    def handle_entry_focus_in(_event: tk.Event) -> None:
        canvas_widget.itemconfigure(input_box_item, image=focus_outline_photo)

    def handle_entry_focus_out(_event: tk.Event) -> None:
        canvas_widget.itemconfigure(input_box_item, image=normal_outline_photo)

    tau_entry.bind("<FocusIn>", handle_entry_focus_in)
    tau_entry.bind("<FocusOut>", handle_entry_focus_out)

    cursor_y = input_box_y + input_box_height + 10
    place_mixed_text_on_canvas(
        canvas_widget,
        "ဥပမာ — τ = 50 ms",
        content_left,
        cursor_y,
        12,
        COLOR_PROFILE_5["foreground_muted"],
    )
    cursor_y += 28

    calculate_button_height = 48
    create_canvas_button(
        canvas_widget,
        content_left,
        cursor_y,
        content_width,
        calculate_button_height,
        "Calculate Frequencies",
        16,
        "bold",
        COLOR_PROFILE_5["button_primary"],
        COLOR_PROFILE_5["button_primary_hover"],
        COLOR_PROFILE_5["accent_yellow"],
        COLOR_PROFILE_5["button_primary_foreground"],
        on_calculate_requested,
        radius=11,
    )
    cursor_y += calculate_button_height + 10

    checklist_button_height = 44
    create_canvas_button(
        canvas_widget,
        content_left,
        cursor_y,
        content_width,
        checklist_button_height,
        "τ မထည့်မီ စစ်ဆေးရန်  ·  Checklist",
        14,
        "bold",
        COLOR_PROFILE_5["button_secondary"],
        COLOR_PROFILE_5["button_secondary_hover"],
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["button_secondary_foreground"],
        on_checklist_requested,
        radius=11,
    )
    cursor_y += checklist_button_height + 14

    status_item_id = place_mixed_text_on_canvas(
        canvas_widget,
        "τ ထည့်ပြီး Frequency များ အလိုအလျောက် တွက်ပေးမည်။",
        content_left,
        cursor_y,
        13,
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
    }


def _get_canvas_image_height(canvas_widget: tk.Canvas, item_id: int) -> int:
    bbox = canvas_widget.bbox(item_id)
    if not bbox:
        return 0
    return bbox[3] - bbox[1]


# ======================= Main results card =======================


def create_result_row_on_canvas(
    canvas_widget: tk.Canvas,
    row_bounds: Tuple[int, int, int, int],
    row_spec: Dict[str, str],
) -> Dict[str, int]:
    row_left, row_top, row_right, row_bottom = row_bounds
    row_width = row_right - row_left
    row_height = row_bottom - row_top

    place_rounded_panel_on_canvas(
        canvas_widget,
        row_left,
        row_top,
        row_width,
        row_height,
        14,
        COLOR_PROFILE_5["surface"],
        COLOR_PROFILE_5["surface_alt"],
    )
    place_rounded_panel_on_canvas(
        canvas_widget,
        row_left + 10,
        row_top + 14,
        4,
        row_height - 28,
        2,
        COLOR_PROFILE_5[row_spec["accent"]],
        None,
    )

    text_left = row_left + 28
    title_item = place_mixed_text_on_canvas(
        canvas_widget,
        row_spec["title"],
        text_left,
        row_top + 12,
        11,
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
    )
    value_item = place_mixed_text_on_canvas(
        canvas_widget,
        row_spec["value"],
        text_left,
        row_top + 29,
        25,
        COLOR_PROFILE_5["foreground"],
        weight="bold",
    )
    detail_item = place_mixed_text_on_canvas(
        canvas_widget,
        row_spec["detail"],
        text_left,
        row_top + 68,
        12,
        COLOR_PROFILE_5["foreground_muted"],
        max_width_px=270,
        line_height_factor=1.45,
    )
    formula_item = place_latex_equation_on_canvas(
        canvas_widget,
        row_spec["formula"],
        row_right - 20,
        row_top + row_height / 2.0,
        38,
        COLOR_PROFILE_5["foreground"],
        max_width_px=208,
        anchor="e",
    )
    return {
        "title_item": title_item,
        "value_item": value_item,
        "detail_item": detail_item,
        "formula_item": formula_item,
    }


def build_results_card_content(canvas_widget: tk.Canvas) -> List[Dict[str, int]]:
    card_left, card_top, card_right, _card_bottom = RESULTS_CARD_BOUNDS
    padding_x = 24
    content_left = card_left + padding_x
    content_right = card_right - padding_x

    place_mixed_text_on_canvas(
        canvas_widget,
        "RESULTS",
        content_left,
        card_top + 20,
        11,
        COLOR_PROFILE_5["foreground_muted"],
        weight="bold",
    )
    place_mixed_text_on_canvas(
        canvas_widget,
        "τ ပြောင်းလျှင် အလိုအလျောက် update ဖြစ်မည်",
        content_right,
        card_top + 18,
        13,
        COLOR_PROFILE_5["foreground_muted"],
        anchor="ne",
    )

    row_top_start = card_top + 50
    row_height = 112
    row_gap = 9
    rows: List[Dict[str, int]] = []
    for row_index, row_spec in enumerate(PLACEHOLDER_RESULT_ROWS):
        row_top = row_top_start + row_index * (row_height + row_gap)
        rows.append(
            create_result_row_on_canvas(
                canvas_widget,
                (content_left, row_top, content_right, row_top + row_height),
                row_spec,
            )
        )
    return rows


# ======================= Result update logic =======================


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
        13,
        color_hex,
        max_width_px=float(input_state["status_max_width"]),
        line_height_factor=1.5,
    )


def reset_result_displays_to_placeholders(
    canvas_widget: tk.Canvas,
    result_rows: List[Dict[str, int]],
) -> None:
    for row_widgets, row_spec in zip(result_rows, PLACEHOLDER_RESULT_ROWS):
        update_mixed_text_canvas_item(
            canvas_widget,
            row_widgets["value_item"],
            row_spec["value"],
            25,
            COLOR_PROFILE_5["foreground"],
            weight="bold",
        )
        update_mixed_text_canvas_item(
            canvas_widget,
            row_widgets["detail_item"],
            row_spec["detail"],
            12,
            COLOR_PROFILE_5["foreground_muted"],
            max_width_px=270,
            line_height_factor=1.45,
        )


def update_result_displays_from_tau(
    canvas_widget: tk.Canvas,
    tau_ms: float,
    result_rows: List[Dict[str, int]],
) -> None:
    bandwidth_hz = calculate_motor_bandwidth_hz_from_tau_ms(tau_ms)
    sampling_min_hz, sampling_max_hz = calculate_sampling_frequency_range_hz(bandwidth_hz)
    debug_min_hz, debug_recommended_hz, debug_high_res_hz = (
        calculate_debug_log_frequency_targets_hz(bandwidth_hz)
    )
    recommended_period_ms = calculate_period_ms_from_frequency_hz(sampling_max_hz)

    value_texts = [
        format_frequency_hz(bandwidth_hz),
        format_frequency_hz(sampling_max_hz),
        format_frequency_hz(debug_recommended_hz),
    ]
    detail_texts = [
        f"τ = {tau_ms:g} ms · Open-loop velocity plant",
        (
            f"Recommended 20× · Ts = {format_period_ms(recommended_period_ms)}\n"
            f"Range 10×–20×: {format_frequency_hz(sampling_min_hz)}–{format_frequency_hz(sampling_max_hz)}"
        ),
        (
            f"Recommended 20× · Min 10×: {format_frequency_hz(debug_min_hz)}\n"
            f"High-res 50×: {format_frequency_hz(debug_high_res_hz)}"
        ),
    ]

    for row_widgets, value_text, detail_text in zip(
        result_rows,
        value_texts,
        detail_texts,
    ):
        update_mixed_text_canvas_item(
            canvas_widget,
            row_widgets["value_item"],
            value_text,
            25,
            COLOR_PROFILE_5["foreground"],
            weight="bold",
        )
        update_mixed_text_canvas_item(
            canvas_widget,
            row_widgets["detail_item"],
            detail_text,
            12,
            COLOR_PROFILE_5["foreground_muted"],
            max_width_px=270,
            line_height_factor=1.45,
        )


def handle_tau_input_change(
    canvas_widget: tk.Canvas,
    tau_variable: tk.StringVar,
    input_state: Dict[str, object],
    result_rows: List[Dict[str, int]],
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


# ======================= Checklist dialog =======================


def compose_checklist_content_image(content_width: int) -> Image.Image:
    padding_x = 10
    content_blocks: List[Tuple[Image.Image, int, int]] = []
    total_height = 0
    cursor_y = 0

    for section_index, (section_heading, body_lines) in enumerate(
        FIRST_ORDER_CHECKLIST_SECTIONS
    ):
        if section_index > 0:
            cursor_y += 22
        heading_image = render_mixed_text_image(
            section_heading,
            18,
            COLOR_PROFILE_5["accent_yellow"],
            weight="bold",
            max_width_px=content_width - 2 * padding_x,
            line_height_factor=1.4,
        )
        content_blocks.append((heading_image, padding_x, cursor_y))
        cursor_y += heading_image.height + 8

        for body_line in body_lines:
            if not body_line:
                cursor_y += 8
                continue
            leading_spaces = len(body_line) - len(body_line.lstrip(" "))
            indent_px = padding_x + (min(leading_spaces, 4) * 9)
            stripped_line = body_line.strip()
            body_image = render_mixed_text_image(
                stripped_line,
                14,
                COLOR_PROFILE_5["foreground"],
                max_width_px=content_width - indent_px - padding_x,
                line_height_factor=1.55,
            )
            content_blocks.append((body_image, indent_px, cursor_y))
            cursor_y += body_image.height + 4

    total_height = max(1, cursor_y + padding_x)
    content_image = Image.new("RGBA", (content_width, total_height), (0, 0, 0, 0))
    for block_image, block_x, block_y in content_blocks:
        content_image.alpha_composite(block_image, (int(block_x), int(block_y)))
    return content_image


CHECKLIST_CONTENT_PHOTO_CACHE: Dict[int, ImageTk.PhotoImage] = {}


def get_checklist_content_photo(content_width: int) -> ImageTk.PhotoImage:
    cached_photo = CHECKLIST_CONTENT_PHOTO_CACHE.get(content_width)
    if cached_photo is not None:
        return cached_photo
    content_image = compose_checklist_content_image(content_width)
    photo = ImageTk.PhotoImage(content_image)
    CHECKLIST_CONTENT_PHOTO_CACHE[content_width] = photo
    return photo


def bind_mousewheel_scrolling_to_canvas(scroll_canvas: tk.Canvas) -> None:
    def scroll_canvas_view(event: tk.Event) -> str:
        if getattr(event, "num", None) == 4:
            delta_units = -1
        elif getattr(event, "num", None) == 5:
            delta_units = 1
        else:
            delta_units = -1 if event.delta > 0 else 1
        scroll_canvas.yview_scroll(delta_units, "units")
        return "break"

    scroll_canvas.bind_all("<MouseWheel>", scroll_canvas_view)
    scroll_canvas.bind_all("<Button-4>", scroll_canvas_view)
    scroll_canvas.bind_all("<Button-5>", scroll_canvas_view)


def close_checklist_dialog(
    dialog_window: tk.Toplevel,
    parent_window: tk.Misc,
) -> None:
    for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
        try:
            dialog_window.unbind_all(sequence)
        except tk.TclError:
            pass
    try:
        dialog_window.grab_release()
    except tk.TclError:
        pass
    dialog_window.destroy()
    if hasattr(parent_window, "checklist_dialog"):
        delattr(parent_window, "checklist_dialog")


def create_styled_dialog_scrollbar(
    parent_window: tk.Toplevel,
    target_canvas: tk.Canvas,
    x_position: int,
    y_position: int,
    height: int,
    width: int = 10,
) -> tk.Canvas:
    scrollbar_canvas = tk.Canvas(
        parent_window,
        width=width,
        height=height,
        bg=COLOR_PROFILE_5["background"],
        highlightthickness=0,
        bd=0,
    )
    scrollbar_canvas.place(x=x_position, y=y_position)
    track_photo = get_rounded_panel_photo(
        width,
        height,
        width // 2,
        COLOR_PROFILE_5["surface_deep"],
        None,
    )
    scrollbar_canvas.track_photo = track_photo
    scrollbar_canvas.create_image(0, 0, image=track_photo, anchor="nw")
    thumb_item_id = scrollbar_canvas.create_image(2, 2, anchor="nw")
    scrollbar_state: Dict[str, object] = {
        "first": 0.0,
        "last": 1.0,
        "thumb_height": 40,
        "thumb_top": 2,
        "drag_offset": None,
    }

    def update_scrollbar_thumb(first_fraction: str, last_fraction: str) -> None:
        first_value = float(first_fraction)
        last_value = float(last_fraction)
        visible_fraction = max(0.0, min(1.0, last_value - first_value))
        thumb_height = max(34, int(round(height * visible_fraction)))
        thumb_photo = get_rounded_panel_photo(
            width - 4,
            thumb_height,
            (width - 4) // 2,
            COLOR_PROFILE_5["foreground_muted"],
            None,
        )
        scrollbar_state["first"] = first_value
        scrollbar_state["last"] = last_value
        scrollbar_state["thumb_height"] = thumb_height
        max_thumb_top = max(2, height - thumb_height - 2)
        thumb_top = 2 + int(round(first_value * max(1, max_thumb_top - 2)))
        scrollbar_state["thumb_top"] = thumb_top
        scrollbar_canvas.itemconfigure(
            thumb_item_id,
            image=thumb_photo,
            state="normal" if visible_fraction < 0.999 else "hidden",
        )
        scrollbar_canvas.coords(thumb_item_id, 2, thumb_top)

    def jump_to_scroll_position(pointer_y: float) -> None:
        thumb_height = int(scrollbar_state["thumb_height"])
        travel_distance = max(1, height - thumb_height - 4)
        target_fraction = (pointer_y - 2 - thumb_height / 2.0) / travel_distance
        target_canvas.yview_moveto(max(0.0, min(1.0, target_fraction)))

    def handle_scrollbar_press(event: tk.Event) -> None:
        thumb_top = int(scrollbar_state["thumb_top"])
        thumb_height = int(scrollbar_state["thumb_height"])
        if thumb_top <= event.y <= thumb_top + thumb_height:
            scrollbar_state["drag_offset"] = event.y - thumb_top
        else:
            scrollbar_state["drag_offset"] = thumb_height / 2.0
            jump_to_scroll_position(event.y)

    def handle_scrollbar_drag(event: tk.Event) -> None:
        drag_offset = scrollbar_state.get("drag_offset")
        if drag_offset is None:
            return
        thumb_height = int(scrollbar_state["thumb_height"])
        travel_distance = max(1, height - thumb_height - 4)
        target_fraction = (event.y - float(drag_offset) - 2) / travel_distance
        target_canvas.yview_moveto(max(0.0, min(1.0, target_fraction)))

    def handle_scrollbar_release(_event: tk.Event) -> None:
        scrollbar_state["drag_offset"] = None

    scrollbar_canvas.bind("<Button-1>", handle_scrollbar_press)
    scrollbar_canvas.bind("<B1-Motion>", handle_scrollbar_drag)
    scrollbar_canvas.bind("<ButtonRelease-1>", handle_scrollbar_release)
    target_canvas.configure(yscrollcommand=update_scrollbar_thumb)
    scrollbar_canvas.update_scrollbar_thumb = update_scrollbar_thumb
    return scrollbar_canvas


def create_checklist_dialog(parent_window: tk.Tk) -> None:
    existing_dialog = getattr(parent_window, "checklist_dialog", None)
    if existing_dialog is not None and existing_dialog.winfo_exists():
        existing_dialog.lift()
        existing_dialog.focus_force()
        return

    dialog_window = tk.Toplevel(parent_window)
    dialog_window.title("First-order τ — မထည့်မီ စစ်ဆေးရန်")
    dialog_window.configure(bg=COLOR_PROFILE_5["background"])
    dialog_window.resizable(False, False)
    parent_window.checklist_dialog = dialog_window
    center_toplevel_over_parent(dialog_window, parent_window, DIALOG_WIDTH, DIALOG_HEIGHT)

    dialog_canvas = tk.Canvas(
        dialog_window,
        width=DIALOG_WIDTH,
        height=DIALOG_HEIGHT,
        bg=COLOR_PROFILE_5["background"],
        highlightthickness=0,
        bd=0,
    )
    dialog_canvas.pack(fill="both", expand=True)

    dialog_panel_bounds = (24, 96, DIALOG_WIDTH - 24, DIALOG_HEIGHT - 22)
    dialog_background_photo = create_profile_five_background_photo(
        DIALOG_WIDTH,
        DIALOG_HEIGHT,
        dialog_panel_bounds,
    )
    dialog_canvas.dialog_background_photo = dialog_background_photo
    dialog_canvas.create_image(0, 0, image=dialog_background_photo, anchor="nw")

    place_rounded_panel_on_canvas(
        dialog_canvas,
        24,
        20,
        DIALOG_WIDTH - 48,
        62,
        16,
        COLOR_PROFILE_5["table_header"],
        COLOR_PROFILE_5["foreground_muted"],
    )
    place_mixed_text_on_canvas(
        dialog_canvas,
        "τ မထည့်မီ ဆောင်ရွက်သင့်သည်များ",
        48,
        51,
        20,
        COLOR_PROFILE_5["foreground"],
        weight="bold",
        anchor="w",
    )
    place_mixed_text_on_canvas(
        dialog_canvas,
        "First-order Motor Velocity Model Checklist",
        DIALOG_WIDTH - 48,
        51,
        13,
        COLOR_PROFILE_5["foreground_muted"],
        anchor="e",
    )

    content_left = 48
    content_top = 104
    content_width = DIALOG_WIDTH - 96 - 16
    content_height = DIALOG_HEIGHT - 104 - 86

    scroll_canvas = tk.Canvas(
        dialog_window,
        width=content_width,
        height=content_height,
        bg=COLOR_PROFILE_5["surface_deep"],
        highlightthickness=1,
        highlightbackground=COLOR_PROFILE_5["surface_alt"],
        bd=0,
    )
    scroll_canvas.place(x=content_left, y=content_top)

    checklist_photo = get_checklist_content_photo(content_width - 44)
    scroll_canvas.create_image(
        22,
        20,
        image=checklist_photo,
        anchor="nw",
    )
    scroll_canvas.configure(
        scrollregion=(0, 0, content_width, max(content_height, checklist_photo.height() + 40))
    )

    scrollbar = create_styled_dialog_scrollbar(
        dialog_window,
        scroll_canvas,
        content_left + content_width + 6,
        content_top,
        content_height,
    )
    scroll_canvas.yview_moveto(0.0)
    bind_mousewheel_scrolling_to_canvas(scroll_canvas)
    dialog_window.update_idletasks()
    scrollbar.update_scrollbar_thumb(*scroll_canvas.yview())

    place_mixed_text_on_canvas(
        dialog_canvas,
        "Checklist ပြီးမှ τ ကို ထည့်ပါ။",
        content_left,
        DIALOG_HEIGHT - 60,
        13,
        COLOR_PROFILE_5["foreground_muted"],
    )

    def request_close_dialog() -> None:
        close_checklist_dialog(dialog_window, parent_window)

    create_canvas_button(
        dialog_canvas,
        DIALOG_WIDTH - 48 - 140,
        DIALOG_HEIGHT - 76,
        140,
        44,
        "Close",
        15,
        "bold",
        COLOR_PROFILE_5["button_primary"],
        COLOR_PROFILE_5["button_primary_hover"],
        COLOR_PROFILE_5["accent_yellow"],
        COLOR_PROFILE_5["button_primary_foreground"],
        request_close_dialog,
        radius=11,
    )
    dialog_window.protocol("WM_DELETE_WINDOW", request_close_dialog)
    dialog_window.bind("<Escape>", lambda _event: request_close_dialog())
    dialog_window.transient(parent_window)
    try:
        dialog_window.grab_set()
    except tk.TclError:
        pass
    dialog_window.focus_force()


# ======================= Application entry point =======================


def build_and_run_main_window() -> None:
    root_window = tk.Tk()
    configure_main_window(root_window)

    main_canvas = tk.Canvas(
        root_window,
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
        bg=COLOR_PROFILE_5["background"],
        highlightthickness=0,
        bd=0,
    )
    main_canvas.pack(fill="both", expand=True)

    background_photo = create_profile_five_background_photo(
        WINDOW_WIDTH,
        WINDOW_HEIGHT,
        GLASS_PANEL_BOUNDS,
        card_shadow_bounds=[
            INPUT_CARD_BOUNDS,
            RESULTS_CARD_BOUNDS,
        ],
    )
    main_canvas.profile_five_background_photo = background_photo
    main_canvas.create_image(0, 0, image=background_photo, anchor="nw")

    draw_main_header_on_canvas(main_canvas)
    main_canvas.pipeline_active_tab_index = 0
    draw_pipeline_tab_bar_on_canvas(main_canvas, 0)
    draw_footer_on_canvas(main_canvas)

    place_rounded_panel_on_canvas(
        main_canvas,
        INPUT_CARD_BOUNDS[0],
        INPUT_CARD_BOUNDS[1],
        INPUT_CARD_BOUNDS[2] - INPUT_CARD_BOUNDS[0],
        INPUT_CARD_BOUNDS[3] - INPUT_CARD_BOUNDS[1],
        18,
        COLOR_PROFILE_5["surface_deep"],
        COLOR_PROFILE_5["surface_alt"],
    )
    place_rounded_panel_on_canvas(
        main_canvas,
        RESULTS_CARD_BOUNDS[0],
        RESULTS_CARD_BOUNDS[1],
        RESULTS_CARD_BOUNDS[2] - RESULTS_CARD_BOUNDS[0],
        RESULTS_CARD_BOUNDS[3] - RESULTS_CARD_BOUNDS[1],
        18,
        COLOR_PROFILE_5["surface_deep"],
        COLOR_PROFILE_5["surface_alt"],
    )

    result_rows = build_results_card_content(main_canvas)
    input_state: Dict[str, object] = {}

    def handle_calculate_action() -> None:
        handle_tau_input_change(
            main_canvas,
            input_state["tau_variable"],
            input_state,
            result_rows,
        )

    def handle_open_checklist_action() -> None:
        create_checklist_dialog(root_window)

    input_state.update(
        build_input_card_content(
            main_canvas,
            handle_calculate_action,
            handle_open_checklist_action,
        )
    )

    input_state["tau_entry"].focus_set()
    root_window.mainloop()


if __name__ == "__main__":
    build_and_run_main_window()
