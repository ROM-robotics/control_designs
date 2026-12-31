"""Window placement, fullscreen state and root window configuration."""

from __future__ import annotations

from typing import Optional

import tkinter as tk
from PIL import Image, ImageTk

from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.rendering.asset_paths import APP_ICON_PATH

APP_ICON_MAX_SIZE_PX = 256


def load_app_icon_photo(
    max_size_px: int = APP_ICON_MAX_SIZE_PX,
) -> Optional[ImageTk.PhotoImage]:
    if not APP_ICON_PATH.exists():
        return None
    try:
        with Image.open(APP_ICON_PATH) as source_image:
            icon_image = source_image.convert("RGBA")
    except OSError:
        return None
    icon_image.thumbnail((max_size_px, max_size_px), Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(icon_image)


def apply_main_window_icon(root_window: tk.Tk) -> None:
    icon_photo = load_app_icon_photo()
    if icon_photo is None:
        return
    root_window.app_icon_photo = icon_photo
    try:
        root_window.iconphoto(True, icon_photo)
    except tk.TclError:
        pass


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


def set_window_fullscreen_state(window: tk.Misc, should_be_fullscreen: bool) -> bool:
    try:
        window.attributes("-fullscreen", should_be_fullscreen)
        return True
    except tk.TclError:
        return False


def toggle_main_window_fullscreen(root_window: tk.Tk) -> None:
    try:
        is_currently_fullscreen = bool(root_window.attributes("-fullscreen"))
    except tk.TclError:
        is_currently_fullscreen = False
    if not set_window_fullscreen_state(root_window, not is_currently_fullscreen):
        return


def configure_main_window(root_window: tk.Tk) -> None:
    root_window.title("R O M    D Y N A M I C S ' s     C o n t r o l    D e s i g n    R e s e a r c h e r")
    root_window.configure(bg=COLOR_PROFILE_5["background"])
    root_window.resizable(True, True)
    screen_width = root_window.winfo_screenwidth()
    screen_height = root_window.winfo_screenheight()
    minimum_width = min(900, screen_width)
    minimum_height = min(580, screen_height)
    root_window.minsize(minimum_width, minimum_height)
    root_window.geometry(f"{screen_width}x{screen_height}+0+0")
    apply_main_window_icon(root_window)
    set_window_fullscreen_state(root_window, True)
