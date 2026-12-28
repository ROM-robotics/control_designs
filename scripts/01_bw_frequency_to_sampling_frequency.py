# -*- coding: utf-8 -*-
"""Tkinter GUI: motor bandwidth -> sampling frequency recommendation.

Uses color profile 5 (blue gradient, translucent-looking center panel).
"""

from __future__ import annotations

import math
import tkinter as tk
import tkinter.font as tkfont
from typing import Callable, Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageTk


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
WINDOW_HEIGHT = 740
DIALOG_WIDTH = 920
DIALOG_HEIGHT = 640

GLASS_PANEL_BOUNDS = (60, 222, 1120, 678)

INPUT_CARD_X = 96
INPUT_CARD_WIDTH = 356
RESULTS_CARD_X = 478
RESULTS_CARD_WIDTH = 610
CARD_TOP_Y = 252
CARD_HEIGHT = 408

PIPELINE_CHIP_WIDTH = 208
PIPELINE_CHIP_HEIGHT = 90
PIPELINE_CHIP_GAP = 56
PIPELINE_CHIP_Y = 108

# ======================= Checklist dialog text =======================

FIRST_ORDER_CHECKLIST_SECTIONS: List[Tuple[str, List[str]]] = [
    (
        "၁။ First-order Model ကိုက်ညီမှုရှိမရှိ အရင်စစ်ပါ",
        [
            "• Step Response သည် Monotonic ဖြစ်ပြီး Overshoot/Oscillation မရှိရပါ။",
            "• Sensor/Encoder Noise နည်းပြီး Dead Time သေးငယ်ရပါမည်။",
            "• .ino က နည်းလမ်းနှစ်ခုနဲ့ တွက်ပြီး နှိုင်းယှဉ်ထားသည် —",
            "    – τ = (t63 − t10) / 0.89464",
            "    – τ = tr / 2.1972   (where tr = t90 − t10)",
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
            "    • t10 = −τ ln(0.9) = 0.10536τ",
            "    • t63.2 = τ",
            "    • t90 = −τ ln(0.1) = 2.3026τ",
            "    • tr = t90 − t10 = 2.1972τ",
            "    • t63 − t10 = 0.89464τ",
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

PIPELINE_TAG_SPECS = [
    ("Navigation", "Path Planning", "background_gradient_start", "table_header"),
    ("ROS 2 Control", "Motion Command", "button_secondary", "foreground_muted"),
    ("UART / USB", "Serial Link", "surface", "foreground_muted"),
    ("MCU", "Motor Loop", "button_primary", "accent_yellow"),
]


# ======================= Small color/image helpers =======================


def hex_color_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    cleaned_hex_color = hex_color.lstrip("#")
    return tuple(
        int(cleaned_hex_color[index : index + 2], 16) for index in (0, 2, 4)
    )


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
    gradient_start_rgb = hex_color_to_rgb(COLOR_PROFILE_5["background_gradient_start"])
    gradient_end_rgb = hex_color_to_rgb(COLOR_PROFILE_5["background_gradient_end"])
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


def create_soft_profile_five_glow_layer(image_width: int, image_height: int) -> Image.Image:
    glow_layer = Image.new("RGBA", (image_width, image_height), (0, 0, 0, 0))
    glow_drawer = ImageDraw.Draw(glow_layer)
    glow_drawer.ellipse(
        [-180, -260, 520, 360],
        fill=(10, 73, 152, 150),
    )
    glow_drawer.ellipse(
        [image_width - 520, -160, image_width + 220, 420],
        fill=(21, 66, 127, 145),
    )
    glow_drawer.ellipse(
        [image_width * 0.42, 300, image_width * 0.78, 760],
        fill=(10, 73, 152, 120),
    )
    glow_drawer.ellipse(
        [image_width * 0.68, 400, image_width * 0.86, 620],
        fill=(248, 245, 6, 20),
    )
    return glow_layer.filter(ImageFilter.GaussianBlur(72))


def create_translucent_glass_panel_layers(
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
        fill=(0, 0, 0, 120),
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


def create_profile_five_background_photo(image_width: int, image_height: int) -> ImageTk.PhotoImage:
    base_layer = Image.new(
        "RGBA",
        (image_width, image_height),
        hex_color_to_rgb(COLOR_PROFILE_5["background"]) + (255,),
    )
    gradient_layer = create_profile_five_gradient_layer(image_width, image_height)
    fade_mask = create_vertical_fade_mask(image_width, image_height, 150, 390)
    composed_background = Image.composite(gradient_layer, base_layer, fade_mask)
    composed_background = Image.alpha_composite(
        composed_background,
        create_soft_profile_five_glow_layer(image_width, image_height),
    )
    shadow_layer, glass_layer = create_translucent_glass_panel_layers(
        image_width,
        image_height,
        GLASS_PANEL_BOUNDS,
    )
    composed_background = Image.alpha_composite(composed_background, shadow_layer)
    composed_background = Image.alpha_composite(composed_background, glass_layer)
    return ImageTk.PhotoImage(composed_background)


# ======================= Small font/window helpers =======================


def choose_available_myanmar_font_family(root_window: tk.Tk) -> str:
    available_families = set(tkfont.families(root_window))
    preferred_families = [
        "Pyidaungsu",
        "Padauk",
        "Noto Sans Myanmar",
        "Myanmar Text",
        "TkDefaultFont",
    ]
    for family_name in preferred_families:
        if family_name in available_families:
            return family_name
    return "TkDefaultFont"


def create_widget_font(
    font_family: str,
    size: int,
    weight: str = "normal",
    slant: str = "roman",
) -> Tuple[str, int, str, str]:
    return (font_family, size, weight, slant)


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


# ======================= Small widget factory helpers =======================


def create_flat_label(
    parent_widget: tk.Misc,
    text_value: str,
    font_spec: Tuple[str, int, str, str],
    foreground_color: str,
    background_color: str,
    **extra_options,
) -> tk.Label:
    return tk.Label(
        parent_widget,
        text=text_value,
        font=font_spec,
        fg=foreground_color,
        bg=background_color,
        **extra_options,
    )


def create_surface_container(
    parent_widget: tk.Misc,
    background_color: str,
    border_color: str,
) -> tk.Frame:
    return tk.Frame(
        parent_widget,
        bg=background_color,
        highlightbackground=border_color,
        highlightcolor=border_color,
        highlightthickness=1,
        bd=0,
    )


def create_hover_button(
    parent_widget: tk.Misc,
    button_text: str,
    command_callback: Callable[[], None],
    normal_background: str,
    hover_background: str,
    pressed_background: str,
    text_color: str,
    font_spec: Tuple[str, int, str, str],
    horizontal_padding: int = 16,
    vertical_padding: int = 10,
) -> tk.Button:
    button = tk.Button(
        parent_widget,
        text=button_text,
        command=command_callback,
        font=font_spec,
        fg=text_color,
        bg=normal_background,
        activebackground=pressed_background,
        activeforeground=text_color,
        relief="flat",
        bd=0,
        highlightthickness=0,
        cursor="hand2",
        padx=horizontal_padding,
        pady=vertical_padding,
    )

    def apply_hover_color(_event: tk.Event) -> None:
        if str(button["state"]) != "disabled":
            button.configure(bg=hover_background)

    def restore_normal_color(_event: tk.Event) -> None:
        if str(button["state"]) != "disabled":
            button.configure(bg=normal_background)

    button.bind("<Enter>", apply_hover_color)
    button.bind("<Leave>", restore_normal_color)
    return button


def draw_rounded_rectangle_on_canvas(
    canvas_widget: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    radius: float,
    **canvas_options,
) -> int:
    point_positions = [
        x1 + radius,
        y1,
        x2 - radius,
        y1,
        x2,
        y1,
        x2,
        y1 + radius,
        x2,
        y2 - radius,
        x2,
        y2,
        x2 - radius,
        y2,
        x1 + radius,
        y2,
        x1,
        y2,
        x1,
        y2 - radius,
        x1,
        y1 + radius,
        x1,
        y1,
    ]
    return canvas_widget.create_polygon(
        point_positions,
        smooth=True,
        splinesteps=36,
        **canvas_options,
    )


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


# ======================= Main canvas drawing helpers =======================


def draw_main_header_on_canvas(
    canvas_widget: tk.Canvas,
    ui_font_family: str,
) -> None:
    title_font = create_widget_font(ui_font_family, 22, "bold")
    subtitle_font = create_widget_font(ui_font_family, 11)
    badge_font = create_widget_font(ui_font_family, 9, "bold")

    canvas_widget.create_text(
        64,
        38,
        text="Bandwidth → Sampling Frequency Calculator",
        anchor="w",
        fill=COLOR_PROFILE_5["foreground"],
        font=title_font,
    )
    canvas_widget.create_text(
        64,
        74,
        text="Motor Time Constant τ မှ Open-loop Bandwidth နှင့် Sampling Frequency အကြံပြုချက်",
        anchor="w",
        fill=COLOR_PROFILE_5["foreground_muted"],
        font=subtitle_font,
    )
    canvas_widget.create_text(
        WINDOW_WIDTH - 64,
        38,
        text="COLOR PROFILE 5",
        anchor="e",
        fill=COLOR_PROFILE_5["accent_yellow"],
        font=badge_font,
    )


def draw_one_pipeline_tag_chip(
    canvas_widget: tk.Canvas,
    x_position: float,
    y_position: float,
    chip_title: str,
    chip_subtitle: str,
    fill_token: str,
    outline_token: str,
    ui_font_family: str,
) -> None:
    chip_width = PIPELINE_CHIP_WIDTH
    chip_height = PIPELINE_CHIP_HEIGHT
    draw_rounded_rectangle_on_canvas(
        canvas_widget,
        x_position,
        y_position,
        x_position + chip_width,
        y_position + chip_height,
        radius=16,
        fill=COLOR_PROFILE_5[fill_token],
        outline=COLOR_PROFILE_5[outline_token],
        width=2,
    )
    is_mcu_chip = chip_title == "MCU"
    title_color = COLOR_PROFILE_5["foreground"] if not is_mcu_chip else COLOR_PROFILE_5["button_primary_foreground"]
    subtitle_color = (
        COLOR_PROFILE_5["foreground_muted"] if not is_mcu_chip else COLOR_PROFILE_5["foreground"]
    )
    canvas_widget.create_text(
        x_position + chip_width / 2,
        y_position + 32,
        text=chip_title,
        fill=title_color,
        font=create_widget_font(ui_font_family, 13, "bold"),
    )
    canvas_widget.create_text(
        x_position + chip_width / 2,
        y_position + 62,
        text=chip_subtitle,
        fill=subtitle_color,
        font=create_widget_font(ui_font_family, 9),
    )


def draw_control_pipeline_tags_on_canvas(
    canvas_widget: tk.Canvas,
    ui_font_family: str,
) -> None:
    total_pipeline_width = (
        len(PIPELINE_TAG_SPECS) * PIPELINE_CHIP_WIDTH
        + (len(PIPELINE_TAG_SPECS) - 1) * PIPELINE_CHIP_GAP
    )
    start_x_position = (WINDOW_WIDTH - total_pipeline_width) / 2
    arrow_y_position = PIPELINE_CHIP_Y + PIPELINE_CHIP_HEIGHT / 2

    for tag_index, (chip_title, chip_subtitle, fill_token, outline_token) in enumerate(
        PIPELINE_TAG_SPECS
    ):
        chip_x_position = start_x_position + tag_index * (
            PIPELINE_CHIP_WIDTH + PIPELINE_CHIP_GAP
        )
        draw_one_pipeline_tag_chip(
            canvas_widget,
            chip_x_position,
            PIPELINE_CHIP_Y,
            chip_title,
            chip_subtitle,
            fill_token,
            outline_token,
            ui_font_family,
        )
        if tag_index < len(PIPELINE_TAG_SPECS) - 1:
            arrow_start_x = chip_x_position + PIPELINE_CHIP_WIDTH + 10
            arrow_end_x = chip_x_position + PIPELINE_CHIP_WIDTH + PIPELINE_CHIP_GAP - 10
            canvas_widget.create_line(
                arrow_start_x,
                arrow_y_position,
                arrow_end_x,
                arrow_y_position,
                fill=COLOR_PROFILE_5["foreground_muted"],
                width=2,
                arrow=tk.LAST,
                arrowshape=(10, 12, 5),
            )


def draw_footer_formulas_on_canvas(
    canvas_widget: tk.Canvas,
    ui_font_family: str,
) -> None:
    footer_font = create_widget_font(ui_font_family, 10)
    footer_note_font = create_widget_font(ui_font_family, 9)
    canvas_widget.create_text(
        WINDOW_WIDTH / 2,
        697,
        text="f_BW = 1 / (2πτ)   •   f_s = 10×–20× f_BW   •   Debug Log ≈ 20× f_BW",
        fill=COLOR_PROFILE_5["foreground"],
        font=footer_font,
    )
    canvas_widget.create_text(
        WINDOW_WIDTH / 2,
        719,
        text="Open-loop First-order Motor Velocity Model အတွက် အကြံပြုတွက်ချက်မှု",
        fill=COLOR_PROFILE_5["foreground_muted"],
        font=footer_note_font,
    )


# ======================= Input and results card builders =======================


def create_and_place_input_card(
    root_window: tk.Tk,
    ui_font_family: str,
    on_calculate_requested: Callable[[], None],
    on_open_checklist_requested: Callable[[], None],
) -> Dict[str, object]:
    card_frame = create_surface_container(
        root_window,
        COLOR_PROFILE_5["surface_deep"],
        COLOR_PROFILE_5["surface_alt"],
    )
    card_frame.place(
        x=INPUT_CARD_X,
        y=CARD_TOP_Y,
        width=INPUT_CARD_WIDTH,
        height=CARD_HEIGHT,
    )
    inner_frame = tk.Frame(card_frame, bg=COLOR_PROFILE_5["surface_deep"])
    inner_frame.pack(fill="both", expand=True, padx=24, pady=22)

    create_flat_label(
        inner_frame,
        "INPUT",
        create_widget_font(ui_font_family, 9, "bold"),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["surface_deep"],
    ).pack(anchor="w")
    create_flat_label(
        inner_frame,
        "Motor Time Constant  τ",
        create_widget_font(ui_font_family, 17, "bold"),
        COLOR_PROFILE_5["foreground"],
        COLOR_PROFILE_5["surface_deep"],
    ).pack(anchor="w", pady=(2, 6))
    create_flat_label(
        inner_frame,
        "First-order velocity plant အတွက် τ (Time Constant) ကို ms ဖြင့် ထည့်ပါ။",
        create_widget_font(ui_font_family, 10),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["surface_deep"],
        wraplength=305,
        justify="left",
    ).pack(anchor="w", pady=(0, 16))

    input_row_frame = tk.Frame(inner_frame, bg=COLOR_PROFILE_5["surface_deep"])
    input_row_frame.pack(fill="x")
    create_flat_label(
        input_row_frame,
        "τ =",
        create_widget_font(ui_font_family, 15, "bold"),
        COLOR_PROFILE_5["accent_yellow"],
        COLOR_PROFILE_5["surface_deep"],
    ).pack(side="left", padx=(0, 8))

    tau_variable = tk.StringVar()
    tau_entry = tk.Entry(
        input_row_frame,
        textvariable=tau_variable,
        font=create_widget_font(ui_font_family, 18, "bold"),
        bg=COLOR_PROFILE_5["surface_alt"],
        fg=COLOR_PROFILE_5["foreground"],
        insertbackground=COLOR_PROFILE_5["accent_yellow"],
        relief="flat",
        bd=0,
        highlightthickness=2,
        highlightbackground=COLOR_PROFILE_5["surface_alt"],
        highlightcolor=COLOR_PROFILE_5["accent_yellow"],
        width=10,
    )
    tau_entry.pack(side="left", ipady=6)
    create_flat_label(
        input_row_frame,
        "ms",
        create_widget_font(ui_font_family, 13, "bold"),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["surface_deep"],
    ).pack(side="left", padx=(8, 0))

    create_flat_label(
        inner_frame,
        "ဥပမာ — τ = 50 (ms)",
        create_widget_font(ui_font_family, 9),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["surface_deep"],
    ).pack(anchor="w", pady=(6, 12))

    calculate_button = create_hover_button(
        inner_frame,
        "Calculate Frequencies",
        on_calculate_requested,
        COLOR_PROFILE_5["button_primary"],
        COLOR_PROFILE_5["button_primary_hover"],
        COLOR_PROFILE_5["button_primary_pressed"],
        COLOR_PROFILE_5["button_primary_foreground"],
        create_widget_font(ui_font_family, 11, "bold"),
    )
    calculate_button.pack(fill="x", pady=(0, 10))

    checklist_button = create_hover_button(
        inner_frame,
        "τ မထည့်မီ စစ်ဆေးရန် (Checklist)",
        on_open_checklist_requested,
        COLOR_PROFILE_5["button_secondary"],
        COLOR_PROFILE_5["button_secondary_hover"],
        COLOR_PROFILE_5["background_gradient_end"],
        COLOR_PROFILE_5["button_secondary_foreground"],
        create_widget_font(ui_font_family, 10, "bold"),
        horizontal_padding=10,
        vertical_padding=9,
    )
    checklist_button.pack(fill="x", pady=(0, 12))

    status_label = create_flat_label(
        inner_frame,
        "τ ထည့်ပြီး Frequency များ အလိုအလျောက် တွက်ပေးမည်။",
        create_widget_font(ui_font_family, 9),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["surface_deep"],
        wraplength=305,
        justify="left",
    )
    status_label.pack(anchor="w")

    tau_entry.bind("<KeyRelease>", lambda _event: on_calculate_requested())
    tau_entry.bind("<Return>", lambda _event: on_calculate_requested())

    return {
        "card": card_frame,
        "tau_variable": tau_variable,
        "tau_entry": tau_entry,
        "status_label": status_label,
    }


def create_result_row_widgets(
    parent_frame: tk.Frame,
    row_title: str,
    initial_detail: str,
    accent_color: str,
    ui_font_family: str,
) -> Dict[str, tk.Label]:
    row_container = tk.Frame(
        parent_frame,
        bg=COLOR_PROFILE_5["surface"],
        highlightbackground=COLOR_PROFILE_5["surface_alt"],
        highlightthickness=1,
        bd=0,
    )
    row_container.pack(fill="x", pady=(0, 7))

    accent_bar = tk.Frame(row_container, width=5, bg=accent_color)
    accent_bar.pack(side="left", fill="y")
    accent_bar.pack_propagate(False)

    row_content_frame = tk.Frame(row_container, bg=COLOR_PROFILE_5["surface"])
    row_content_frame.pack(side="left", fill="both", expand=True, padx=16, pady=6)

    create_flat_label(
        row_content_frame,
        row_title,
        create_widget_font(ui_font_family, 8, "bold"),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["surface"],
    ).pack(anchor="w")

    value_label = create_flat_label(
        row_content_frame,
        "— Hz",
        create_widget_font(ui_font_family, 17, "bold"),
        COLOR_PROFILE_5["foreground"],
        COLOR_PROFILE_5["surface"],
    )
    value_label.pack(anchor="w", pady=(2, 1))

    detail_label = create_flat_label(
        row_content_frame,
        initial_detail,
        create_widget_font(ui_font_family, 9),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["surface"],
    )
    detail_label.pack(anchor="w")

    return {"value_label": value_label, "detail_label": detail_label}


def create_and_place_results_card(
    root_window: tk.Tk,
    ui_font_family: str,
) -> Dict[str, object]:
    card_frame = create_surface_container(
        root_window,
        COLOR_PROFILE_5["surface_deep"],
        COLOR_PROFILE_5["surface_alt"],
    )
    card_frame.place(
        x=RESULTS_CARD_X,
        y=CARD_TOP_Y,
        width=RESULTS_CARD_WIDTH,
        height=CARD_HEIGHT,
    )
    inner_frame = tk.Frame(card_frame, bg=COLOR_PROFILE_5["surface_deep"])
    inner_frame.pack(fill="both", expand=True, padx=24, pady=14)

    header_row_frame = tk.Frame(inner_frame, bg=COLOR_PROFILE_5["surface_deep"])
    header_row_frame.pack(fill="x", pady=(0, 8))
    create_flat_label(
        header_row_frame,
        "RESULTS",
        create_widget_font(ui_font_family, 9, "bold"),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["surface_deep"],
    ).pack(side="left")
    create_flat_label(
        header_row_frame,
        "τ ပြောင်းလျှင် အလိုအလျောက် update ဖြစ်မည်",
        create_widget_font(ui_font_family, 9),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["surface_deep"],
    ).pack(side="right")

    bandwidth_row = create_result_row_widgets(
        inner_frame,
        "MOTOR BANDWIDTH FREQUENCY",
        "f_BW = 1 / (2πτ)   ·   Open-loop first-order velocity plant",
        COLOR_PROFILE_5["accent_yellow"],
        ui_font_family,
    )
    sampling_row = create_result_row_widgets(
        inner_frame,
        "SUGGESTED SAMPLING FREQUENCY",
        "Recommended 20× · Range 10×–20× f_BW",
        COLOR_PROFILE_5["button_primary"],
        ui_font_family,
    )
    debug_log_row = create_result_row_widgets(
        inner_frame,
        "DEBUG LOG FREQUENCY",
        "Recommended 20× f_BW · Minimum 10× · High-res 50×",
        COLOR_PROFILE_5["foreground_muted"],
        ui_font_family,
    )

    return {
        "bandwidth_row": bandwidth_row,
        "sampling_row": sampling_row,
        "debug_log_row": debug_log_row,
    }


# ======================= Result update logic =======================


def set_status_message(
    status_label: tk.Label,
    message_text: str,
    is_error: bool,
) -> None:
    status_label.configure(
        text=message_text,
        fg=COLOR_PROFILE_5["accent_yellow"] if is_error else COLOR_PROFILE_5["foreground_muted"],
    )


def reset_result_displays_to_placeholders(result_widgets: Dict[str, object]) -> None:
    result_widgets["bandwidth_row"]["value_label"].configure(text="— Hz")
    result_widgets["bandwidth_row"]["detail_label"].configure(
        text="f_BW = 1 / (2πτ)   ·   Open-loop first-order velocity plant"
    )
    result_widgets["sampling_row"]["value_label"].configure(text="— Hz")
    result_widgets["sampling_row"]["detail_label"].configure(
        text="Recommended 20× · Range 10×–20× f_BW"
    )
    result_widgets["debug_log_row"]["value_label"].configure(text="— Hz")
    result_widgets["debug_log_row"]["detail_label"].configure(
        text="Recommended 20× f_BW · Minimum 10× · High-res 50×"
    )


def update_result_displays_from_tau(
    tau_ms: float,
    result_widgets: Dict[str, object],
) -> None:
    bandwidth_hz = calculate_motor_bandwidth_hz_from_tau_ms(tau_ms)
    sampling_min_hz, sampling_max_hz = calculate_sampling_frequency_range_hz(bandwidth_hz)
    debug_min_hz, debug_recommended_hz, debug_high_res_hz = (
        calculate_debug_log_frequency_targets_hz(bandwidth_hz)
    )
    recommended_period_ms = calculate_period_ms_from_frequency_hz(sampling_max_hz)

    result_widgets["bandwidth_row"]["value_label"].configure(
        text=format_frequency_hz(bandwidth_hz)
    )
    result_widgets["bandwidth_row"]["detail_label"].configure(
        text=f"f_BW = 1 / (2πτ)   ·   τ = {tau_ms:g} ms"
    )
    result_widgets["sampling_row"]["value_label"].configure(
        text=f"{format_frequency_hz(sampling_max_hz)}  (20×)"
    )
    result_widgets["sampling_row"]["detail_label"].configure(
        text=(
            f"Range 10×–20×: {format_frequency_hz(sampling_min_hz)} – "
            f"{format_frequency_hz(sampling_max_hz)}   ·   "
            f"Ts = {format_period_ms(recommended_period_ms)}"
        )
    )
    result_widgets["debug_log_row"]["value_label"].configure(
        text=f"{format_frequency_hz(debug_recommended_hz)}  (20×)"
    )
    result_widgets["debug_log_row"]["detail_label"].configure(
        text=(
            f"Min 10×: {format_frequency_hz(debug_min_hz)}   ·   "
            f"High-res 50×: {format_frequency_hz(debug_high_res_hz)}"
        )
    )


def handle_tau_input_change(
    tau_variable: tk.StringVar,
    status_label: tk.Label,
    result_widgets: Dict[str, object],
) -> None:
    try:
        tau_ms = parse_tau_ms_input(tau_variable.get())
    except ValueError as input_error:
        reset_result_displays_to_placeholders(result_widgets)
        error_message = str(input_error)
        if error_message:
            set_status_message(status_label, error_message, is_error=True)
        else:
            set_status_message(
                status_label,
                "τ ထည့်ပြီး Frequency များ အလိုအလျောက် တွက်ပေးမည်။",
                is_error=False,
            )
        return

    update_result_displays_from_tau(tau_ms, result_widgets)
    set_status_message(
        status_label,
        f"τ = {tau_ms:g} ms မှ တွက်ချက်ပြီးပါပြီ။",
        is_error=False,
    )


# ======================= Checklist dialog =======================


def insert_checklist_sections_into_text_widget(
    text_widget: tk.Text,
    ui_font_family: str,
) -> None:
    text_widget.tag_configure(
        "section_heading",
        font=(ui_font_family, 13, "bold"),
        foreground=COLOR_PROFILE_5["accent_yellow"],
        spacing1=12,
        spacing3=4,
    )
    text_widget.tag_configure(
        "section_body",
        font=(ui_font_family, 11),
        foreground=COLOR_PROFILE_5["foreground"],
        spacing1=1,
        spacing3=3,
        lmargin1=8,
        lmargin2=22,
    )
    for section_index, (section_heading, body_lines) in enumerate(
        FIRST_ORDER_CHECKLIST_SECTIONS
    ):
        if section_index > 0:
            text_widget.insert("end", "\n")
        text_widget.insert("end", section_heading + "\n", "section_heading")
        for body_line in body_lines:
            if body_line:
                text_widget.insert("end", body_line + "\n", "section_body")
            else:
                text_widget.insert("end", "\n", "section_body")


def bind_mousewheel_scrolling_to_text_widget(text_widget: tk.Text) -> None:
    def scroll_text_widget(event: tk.Event) -> str:
        if getattr(event, "num", None) == 4:
            delta_units = -1
        elif getattr(event, "num", None) == 5:
            delta_units = 1
        else:
            delta_units = -1 if event.delta > 0 else 1
        text_widget.yview_scroll(delta_units, "units")
        return "break"

    text_widget.bind("<MouseWheel>", scroll_text_widget)
    text_widget.bind("<Button-4>", scroll_text_widget)
    text_widget.bind("<Button-5>", scroll_text_widget)


def close_checklist_dialog(
    dialog_window: tk.Toplevel,
    parent_window: tk.Misc,
) -> None:
    try:
        dialog_window.grab_release()
    except tk.TclError:
        pass
    dialog_window.destroy()
    if hasattr(parent_window, "checklist_dialog"):
        delattr(parent_window, "checklist_dialog")


def create_checklist_dialog(
    parent_window: tk.Tk,
    ui_font_family: str,
) -> None:
    existing_dialog = getattr(parent_window, "checklist_dialog", None)
    if existing_dialog is not None and existing_dialog.winfo_exists():
        existing_dialog.lift()
        existing_dialog.focus_force()
        return

    dialog_window = tk.Toplevel(parent_window)
    dialog_window.title("First-order τ — မထည့်မီ စစ်ဆေးရန်")
    dialog_window.configure(bg=COLOR_PROFILE_5["background"])
    dialog_window.resizable(True, True)
    dialog_window.minsize(760, 520)
    parent_window.checklist_dialog = dialog_window
    center_toplevel_over_parent(dialog_window, parent_window, DIALOG_WIDTH, DIALOG_HEIGHT)

    header_frame = tk.Frame(dialog_window, bg=COLOR_PROFILE_5["table_header"], height=62)
    header_frame.pack(fill="x")
    header_frame.pack_propagate(False)
    create_flat_label(
        header_frame,
        "τ မထည့်မီ ဆောင်ရွက်သင့်သည်များ",
        create_widget_font(ui_font_family, 15, "bold"),
        COLOR_PROFILE_5["foreground"],
        COLOR_PROFILE_5["table_header"],
    ).pack(side="left", padx=24, pady=16)
    create_flat_label(
        header_frame,
        "First-order Motor Velocity Model Checklist",
        create_widget_font(ui_font_family, 10),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["table_header"],
    ).pack(side="right", padx=24, pady=18)

    body_frame = tk.Frame(dialog_window, bg=COLOR_PROFILE_5["background"])
    body_frame.pack(fill="both", expand=True, padx=20, pady=(16, 10))

    checklist_text_widget = tk.Text(
        body_frame,
        wrap="word",
        bg=COLOR_PROFILE_5["surface_deep"],
        fg=COLOR_PROFILE_5["foreground"],
        insertbackground=COLOR_PROFILE_5["foreground"],
        selectbackground=COLOR_PROFILE_5["table_header"],
        selectforeground=COLOR_PROFILE_5["foreground"],
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=COLOR_PROFILE_5["surface_alt"],
        highlightcolor=COLOR_PROFILE_5["surface_alt"],
        padx=22,
        pady=18,
        font=(ui_font_family, 11),
    )
    vertical_scrollbar = tk.Scrollbar(
        body_frame,
        orient="vertical",
        command=checklist_text_widget.yview,
        bg=COLOR_PROFILE_5["surface_alt"],
        troughcolor=COLOR_PROFILE_5["surface_deep"],
        activebackground=COLOR_PROFILE_5["foreground_muted"],
        relief="flat",
        bd=0,
        width=14,
        highlightthickness=0,
    )
    checklist_text_widget.configure(yscrollcommand=vertical_scrollbar.set)
    vertical_scrollbar.pack(side="right", fill="y", padx=(8, 0))
    checklist_text_widget.pack(side="left", fill="both", expand=True)

    insert_checklist_sections_into_text_widget(checklist_text_widget, ui_font_family)
    checklist_text_widget.configure(state="disabled")
    checklist_text_widget.yview_moveto(0.0)
    bind_mousewheel_scrolling_to_text_widget(checklist_text_widget)

    footer_frame = tk.Frame(dialog_window, bg=COLOR_PROFILE_5["background"])
    footer_frame.pack(fill="x", padx=20, pady=(4, 18))
    create_flat_label(
        footer_frame,
        "Checklist ပြီးမှ τ ကို ထည့်ပါ။",
        create_widget_font(ui_font_family, 9),
        COLOR_PROFILE_5["foreground_muted"],
        COLOR_PROFILE_5["background"],
    ).pack(side="left")

    def request_close_dialog() -> None:
        close_checklist_dialog(dialog_window, parent_window)

    close_button = create_hover_button(
        footer_frame,
        "Close",
        request_close_dialog,
        COLOR_PROFILE_5["button_primary"],
        COLOR_PROFILE_5["button_primary_hover"],
        COLOR_PROFILE_5["button_primary_pressed"],
        COLOR_PROFILE_5["button_primary_foreground"],
        create_widget_font(ui_font_family, 10, "bold"),
        horizontal_padding=18,
        vertical_padding=8,
    )
    close_button.pack(side="right")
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
    ui_font_family = choose_available_myanmar_font_family(root_window)

    main_canvas = tk.Canvas(
        root_window,
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
        bg=COLOR_PROFILE_5["background"],
        highlightthickness=0,
        bd=0,
    )
    main_canvas.pack(fill="both", expand=True)

    background_photo = create_profile_five_background_photo(WINDOW_WIDTH, WINDOW_HEIGHT)
    main_canvas.profile_five_background_photo = background_photo  # keep reference alive
    main_canvas.create_image(0, 0, image=background_photo, anchor="nw")

    draw_main_header_on_canvas(main_canvas, ui_font_family)
    draw_control_pipeline_tags_on_canvas(main_canvas, ui_font_family)
    draw_footer_formulas_on_canvas(main_canvas, ui_font_family)

    result_widgets = create_and_place_results_card(root_window, ui_font_family)
    input_widgets: Dict[str, object] = {}

    def handle_calculate_action() -> None:
        handle_tau_input_change(
            input_widgets["tau_variable"],
            input_widgets["status_label"],
            result_widgets,
        )

    def handle_open_checklist_action() -> None:
        create_checklist_dialog(root_window, ui_font_family)

    input_widgets.update(
        create_and_place_input_card(
            root_window,
            ui_font_family,
            handle_calculate_action,
            handle_open_checklist_action,
        )
    )

    input_widgets["tau_entry"].focus_set()
    root_window.mainloop()


if __name__ == "__main__":
    build_and_run_main_window()
