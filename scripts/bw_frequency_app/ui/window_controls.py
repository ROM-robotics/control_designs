"""Window placement, fullscreen state and root window configuration."""

from __future__ import annotations

import tkinter as tk

from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5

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
    set_window_fullscreen_state(root_window, True)
