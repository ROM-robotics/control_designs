"""Main window header and footer canvas text."""

from __future__ import annotations

from typing import Dict

import tkinter as tk

from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.layout.responsive_layout import scale_font_px
from bw_frequency_app.ui.canvas_text import place_mixed_text_on_canvas

def draw_main_header_on_canvas(
    canvas_widget: tk.Canvas,
    layout: Dict[str, object],
) -> None:
    font_scale = float(layout["font_scale"])
    header_x = int(layout["header_title_x"])
    place_mixed_text_on_canvas(
        canvas_widget,
        "R O M    D Y N A M I C S ' s     C o n t r o l    D e s i g n    R e s e a r c h e r",
        header_x,
        int(layout["header_title_y"]),
        scale_font_px(26, font_scale),
        COLOR_PROFILE_5["foreground"],
        weight="bold",
    )
    place_mixed_text_on_canvas(
        canvas_widget,
        "Motor τ နှင့် Sample Frequency f_s မှ Frequency / Baud Rate အကြံပြုချက်",
        header_x,
        int(layout["header_subtitle_y"]),
        scale_font_px(14, font_scale),
        COLOR_PROFILE_5["foreground_muted"],
    )


def draw_footer_on_canvas(
    canvas_widget: tk.Canvas,
    layout: Dict[str, object],
) -> None:
    font_scale = float(layout["font_scale"])
    place_mixed_text_on_canvas(
        canvas_widget,
        "Open-loop motor · Protocol 2 UART/USB နှင့် ROS 2 Control အကြံပြုတွက်ချက်မှု",
        float(layout["width"]) / 2.0,
        int(layout["footer_y"]),
        scale_font_px(13, font_scale),
        COLOR_PROFILE_5["foreground_muted"],
        anchor="center",
        align="center",
    )
