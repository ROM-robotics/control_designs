"""Modal checklist dialog with scrollable rendered content."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import tkinter as tk
from PIL import Image, ImageTk

from bw_frequency_app.config.app_content import FIRST_ORDER_CHECKLIST_SECTIONS
from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.config.layout_constants import DIALOG_HEIGHT, DIALOG_WIDTH
from bw_frequency_app.layout.responsive_layout import (
    scale_control_px,
    scale_font_px,
    scale_layout_px,
)
from bw_frequency_app.rendering.pil_text import render_mixed_text_image
from bw_frequency_app.ui.background_provider import BackgroundPhotoProvider
from bw_frequency_app.ui.canvas_buttons import create_canvas_button
from bw_frequency_app.ui.canvas_text import (
    get_rounded_panel_photo,
    place_mixed_text_on_canvas,
    place_rounded_panel_on_canvas,
)
from bw_frequency_app.ui.window_controls import center_toplevel_over_parent

CHECKLIST_CONTENT_PHOTO_CACHE: Dict[Tuple[int, float], ImageTk.PhotoImage] = {}
DIALOG_BACKGROUND_PROVIDER = BackgroundPhotoProvider(max_cached_entries=2)

def compose_checklist_content_image(
    content_width: int,
    scale: float = 1.0,
) -> Image.Image:
    padding_x = scale_layout_px(10, scale)
    content_blocks: List[Tuple[Image.Image, int, int]] = []
    cursor_y = 0

    for section_index, (section_heading, body_lines) in enumerate(
        FIRST_ORDER_CHECKLIST_SECTIONS
    ):
        if section_index > 0:
            cursor_y += scale_layout_px(22, scale)
        heading_image = render_mixed_text_image(
            section_heading,
            scale_layout_px(18, scale),
            COLOR_PROFILE_5["accent_yellow"],
            weight="bold",
            max_width_px=content_width - 2 * padding_x,
            line_height_factor=1.4,
        )
        content_blocks.append((heading_image, padding_x, cursor_y))
        cursor_y += heading_image.height + scale_layout_px(8, scale)

        for body_line in body_lines:
            if not body_line:
                cursor_y += scale_layout_px(8, scale)
                continue
            leading_spaces = len(body_line) - len(body_line.lstrip(" "))
            indent_px = padding_x + (min(leading_spaces, 4) * scale_layout_px(9, scale))
            stripped_line = body_line.strip()
            body_image = render_mixed_text_image(
                stripped_line,
                scale_layout_px(14, scale),
                COLOR_PROFILE_5["foreground"],
                max_width_px=content_width - indent_px - padding_x,
                line_height_factor=1.55,
            )
            content_blocks.append((body_image, indent_px, cursor_y))
            cursor_y += body_image.height + scale_layout_px(4, scale)

    total_height = max(1, cursor_y + padding_x)
    content_image = Image.new("RGBA", (content_width, total_height), (0, 0, 0, 0))
    for block_image, block_x, block_y in content_blocks:
        content_image.alpha_composite(block_image, (int(block_x), int(block_y)))
    return content_image


def get_checklist_content_photo(
    content_width: int,
    scale: float = 1.0,
) -> ImageTk.PhotoImage:
    cache_key = (content_width, scale)
    cached_photo = CHECKLIST_CONTENT_PHOTO_CACHE.get(cache_key)
    if cached_photo is not None:
        return cached_photo
    content_image = compose_checklist_content_image(content_width, scale)
    opaque_image = Image.new(
        "RGB",
        content_image.size,
        COLOR_PROFILE_5["surface_deep"],
    )
    opaque_image.paste(content_image, (0, 0), content_image)
    photo = ImageTk.PhotoImage(opaque_image)
    CHECKLIST_CONTENT_PHOTO_CACHE[cache_key] = photo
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

    screen_width = max(1, parent_window.winfo_screenwidth())
    screen_height = max(1, parent_window.winfo_screenheight())
    dialog_scale = min(screen_width / 1500.0, screen_height / 940.0)
    dialog_scale = max(0.72, min(1.8, dialog_scale))
    dialog_scale = min(
        dialog_scale,
        max(0.6, (screen_width - 60) / DIALOG_WIDTH),
        max(0.6, (screen_height - 80) / DIALOG_HEIGHT),
    )

    def dialog_px(base_px: float) -> int:
        return max(1, int(round(base_px * dialog_scale)))

    dialog_width = dialog_px(DIALOG_WIDTH)
    dialog_height = dialog_px(DIALOG_HEIGHT)

    dialog_window = tk.Toplevel(parent_window)
    dialog_window.title("First-order τ — မထည့်မီ စစ်ဆေးရန်")
    dialog_window.configure(bg=COLOR_PROFILE_5["background"])
    dialog_window.resizable(False, False)
    parent_window.checklist_dialog = dialog_window
    center_toplevel_over_parent(dialog_window, parent_window, dialog_width, dialog_height)

    dialog_canvas = tk.Canvas(
        dialog_window,
        width=dialog_width,
        height=dialog_height,
        bg=COLOR_PROFILE_5["background"],
        highlightthickness=0,
        bd=0,
    )
    dialog_canvas.pack(fill="both", expand=True)

    dialog_panel_bounds = (
        dialog_px(24),
        dialog_px(96),
        dialog_width - dialog_px(24),
        dialog_height - dialog_px(22),
    )
    dialog_background_photo = DIALOG_BACKGROUND_PROVIDER.get_photo(
        dialog_width,
        dialog_height,
        dialog_panel_bounds,
        dialog_scale,
    )
    dialog_canvas.dialog_background_photo = dialog_background_photo
    dialog_canvas.create_image(0, 0, image=dialog_background_photo, anchor="nw")

    place_rounded_panel_on_canvas(
        dialog_canvas,
        dialog_px(24),
        dialog_px(20),
        dialog_width - dialog_px(48),
        dialog_px(62),
        dialog_px(16),
        COLOR_PROFILE_5["table_header"],
        COLOR_PROFILE_5["foreground_muted"],
    )
    place_mixed_text_on_canvas(
        dialog_canvas,
        "τ မထည့်မီ ဆောင်ရွက်သင့်သည်များ",
        dialog_px(48),
        dialog_px(51),
        dialog_px(20),
        COLOR_PROFILE_5["foreground"],
        weight="bold",
        anchor="w",
    )
    place_mixed_text_on_canvas(
        dialog_canvas,
        "First-order Motor Velocity Model Checklist",
        dialog_width - dialog_px(48),
        dialog_px(51),
        dialog_px(13),
        COLOR_PROFILE_5["foreground_muted"],
        anchor="e",
    )

    content_left = dialog_px(48)
    content_top = dialog_px(104)
    content_width = dialog_width - dialog_px(96) - dialog_px(16)
    content_height = dialog_height - dialog_px(104) - dialog_px(86)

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

    checklist_photo = get_checklist_content_photo(
        content_width - dialog_px(44),
        dialog_scale,
    )
    scroll_canvas.create_image(
        dialog_px(22),
        dialog_px(20),
        image=checklist_photo,
        anchor="nw",
    )
    scroll_canvas.configure(
        scrollregion=(
            0,
            0,
            content_width,
            max(content_height, checklist_photo.height() + dialog_px(40)),
        )
    )

    scrollbar = create_styled_dialog_scrollbar(
        dialog_window,
        scroll_canvas,
        content_left + content_width + dialog_px(6),
        content_top,
        content_height,
        width=max(8, dialog_px(10)),
    )
    scroll_canvas.yview_moveto(0.0)
    bind_mousewheel_scrolling_to_canvas(scroll_canvas)
    dialog_window.update_idletasks()
    scrollbar.update_scrollbar_thumb(*scroll_canvas.yview())

    place_mixed_text_on_canvas(
        dialog_canvas,
        "Checklist ပြီးမှ τ ကို ထည့်ပါ။",
        content_left,
        dialog_height - dialog_px(60),
        dialog_px(13),
        COLOR_PROFILE_5["foreground_muted"],
    )

    def request_close_dialog() -> None:
        close_checklist_dialog(dialog_window, parent_window)

    create_canvas_button(
        dialog_canvas,
        dialog_width - dialog_px(48) - dialog_px(140),
        dialog_height - dialog_px(76),
        dialog_px(140),
        dialog_px(44),
        "Close",
        dialog_px(15),
        "bold",
        COLOR_PROFILE_5["button_primary"],
        COLOR_PROFILE_5["button_primary_hover"],
        COLOR_PROFILE_5["accent_yellow"],
        COLOR_PROFILE_5["button_primary_foreground"],
        request_close_dialog,
        radius=dialog_px(11),
    )
    dialog_window.protocol("WM_DELETE_WINDOW", request_close_dialog)
    dialog_window.bind("<Escape>", lambda _event: request_close_dialog())
    dialog_window.transient(parent_window)
    try:
        dialog_window.grab_set()
    except tk.TclError:
        pass
    dialog_window.focus_force()
