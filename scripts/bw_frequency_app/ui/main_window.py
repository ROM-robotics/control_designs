"""Main application window assembly, resize handling and entry point."""

from __future__ import annotations

from typing import Dict, Optional, Tuple

import tkinter as tk

from bw_frequency_app.config.app_content import get_tab_input_spec
from bw_frequency_app.config.color_profile_5 import COLOR_PROFILE_5
from bw_frequency_app.layout.responsive_layout import compute_main_layout
from bw_frequency_app.ui.background_provider import BackgroundPhotoProvider
from bw_frequency_app.ui.checklist_dialog import create_checklist_dialog
from bw_frequency_app.ui.header_footer import (
    draw_footer_on_canvas,
    draw_main_header_on_canvas,
)
from bw_frequency_app.ui.input_card import build_input_card_content
from bw_frequency_app.ui.result_updates import handle_active_tab_input_change
from bw_frequency_app.ui.results_card import build_results_card_content
from bw_frequency_app.ui.tab_bar import draw_pipeline_tab_bar_on_canvas
from bw_frequency_app.ui.window_controls import (
    configure_main_window,
    set_window_fullscreen_state,
    toggle_main_window_fullscreen,
)

MAIN_BACKGROUND_PROVIDER = BackgroundPhotoProvider(max_cached_entries=2)
RESIZE_DEBOUNCE_MS = 120


def is_usable_canvas_size(width: int, height: int) -> bool:
    return width >= 200 and height >= 200


def initialize_main_state(root_window: tk.Tk) -> None:
    root_window.tau_variable = tk.StringVar()
    root_window.sample_frequency_variable = tk.StringVar()
    root_window.pipeline_active_tab_index = 0
    root_window.input_state = {}
    root_window.result_rows = []


def get_previous_input_entry(canvas_widget: tk.Canvas) -> Optional[tk.Entry]:
    entry_widget = getattr(canvas_widget, "input_entry_widget", None)
    if entry_widget is None:
        return None
    try:
        if entry_widget.winfo_exists():
            return entry_widget
    except tk.TclError:
        return None
    return None


def read_entry_cursor_index(entry_widget: Optional[tk.Entry]) -> int:
    if entry_widget is None:
        return 0
    try:
        return int(entry_widget.index("insert"))
    except tk.TclError:
        return 0


def destroy_previous_input_entry(canvas_widget: tk.Canvas) -> None:
    previous_entry = get_previous_input_entry(canvas_widget)
    if previous_entry is None:
        return
    try:
        previous_entry.destroy()
    except tk.TclError:
        pass
    canvas_widget.input_entry_widget = None


def restore_input_entry_focus(
    entry_widget: tk.Entry,
    cursor_index: int,
) -> None:
    try:
        if not entry_widget.winfo_exists():
            return
        entry_widget.focus_set()
        entry_widget.icursor(min(cursor_index, len(entry_widget.get())))
        entry_widget.selection_clear()
    except tk.TclError:
        pass


def get_active_tab_variable(
    root_window: tk.Tk,
    active_tab_index: int,
) -> tk.StringVar:
    input_spec = get_tab_input_spec(active_tab_index)
    if input_spec["mode"] == "tau":
        return root_window.tau_variable
    return root_window.sample_frequency_variable


def build_active_tab_content(
    root_window: tk.Tk,
    main_canvas: tk.Canvas,
    layout: Dict[str, object],
    active_tab_index: int,
    restore_focus: bool,
    cursor_index: int,
) -> None:
    main_canvas.delete("tab_content")
    destroy_previous_input_entry(main_canvas)

    def handle_input_changed() -> None:
        handle_active_tab_input_change(
            main_canvas,
            root_window.tau_variable,
            root_window.sample_frequency_variable,
            root_window.input_state,
            root_window.result_rows,
            int(getattr(main_canvas, "pipeline_active_tab_index", 0)),
        )

    def handle_open_checklist_action() -> None:
        create_checklist_dialog(root_window)

    result_rows = build_results_card_content(
        main_canvas,
        layout,
        active_tab_index,
    )
    input_state = build_input_card_content(
        main_canvas,
        layout,
        root_window.tau_variable,
        root_window.sample_frequency_variable,
        active_tab_index,
        handle_input_changed,
        handle_open_checklist_action,
    )
    main_canvas.input_entry_widget = input_state.get("entry")
    root_window.input_state = input_state
    root_window.result_rows = result_rows

    handle_active_tab_input_change(
        main_canvas,
        root_window.tau_variable,
        root_window.sample_frequency_variable,
        input_state,
        result_rows,
        active_tab_index,
    )
    entry_widget = input_state.get("entry")
    if restore_focus and entry_widget is not None:
        restore_input_entry_focus(entry_widget, cursor_index)


def draw_main_window_content(
    root_window: tk.Tk,
    main_canvas: tk.Canvas,
    layout: Dict[str, object],
    restore_focus: bool,
    cursor_index: int,
) -> None:
    main_canvas.current_layout = layout
    destroy_previous_input_entry(main_canvas)
    main_canvas.delete("all")

    background_photo = MAIN_BACKGROUND_PROVIDER.get_photo(
        int(layout["width"]),
        int(layout["height"]),
        layout["glass_bounds"],
        float(layout["scale"]),
        card_bounds_list=[
            layout["input_card_bounds"],
            layout["results_card_bounds"],
        ],
    )
    main_canvas.profile_five_background_photo = background_photo
    main_canvas.create_image(0, 0, image=background_photo, anchor="nw")

    draw_main_header_on_canvas(main_canvas, layout)
    active_tab_index = int(
        getattr(main_canvas, "pipeline_active_tab_index", 0)
    )
    draw_pipeline_tab_bar_on_canvas(main_canvas, layout, active_tab_index)
    draw_footer_on_canvas(main_canvas, layout)

    def handle_pipeline_tab_changed(selected_tab_index: int) -> None:
        active_variable = get_active_tab_variable(root_window, selected_tab_index)
        cursor_end_index = len(active_variable.get())
        build_active_tab_content(
            root_window,
            main_canvas,
            layout,
            selected_tab_index,
            restore_focus=True,
            cursor_index=cursor_end_index,
        )

    main_canvas.on_pipeline_tab_changed = handle_pipeline_tab_changed
    build_active_tab_content(
        root_window,
        main_canvas,
        layout,
        active_tab_index,
        restore_focus=restore_focus,
        cursor_index=cursor_index,
    )


def rebuild_main_window_content(
    root_window: tk.Tk,
    main_canvas: tk.Canvas,
    canvas_width: int,
    canvas_height: int,
    resize_state: Dict[str, object],
    restore_focus: bool = False,
) -> None:
    if not is_usable_canvas_size(canvas_width, canvas_height):
        return
    resize_state["last_size"] = (canvas_width, canvas_height)
    previous_entry = get_previous_input_entry(main_canvas)
    entry_had_focus = (
        previous_entry is not None
        and root_window.focus_get() is previous_entry
    )
    cursor_index = read_entry_cursor_index(previous_entry)
    layout = compute_main_layout(canvas_width, canvas_height)
    draw_main_window_content(
        root_window,
        main_canvas,
        layout,
        restore_focus=restore_focus or entry_had_focus,
        cursor_index=cursor_index,
    )


def schedule_main_window_resize(
    root_window: tk.Tk,
    main_canvas: tk.Canvas,
    resize_state: Dict[str, object],
    new_width: int,
    new_height: int,
) -> None:
    if not is_usable_canvas_size(new_width, new_height):
        return
    if resize_state["last_size"] == (new_width, new_height):
        return
    pending_job = resize_state.get("pending_job")
    if pending_job is not None:
        try:
            root_window.after_cancel(pending_job)
        except tk.TclError:
            pass
    resize_state["pending_size"] = (new_width, new_height)

    def apply_pending_resize() -> None:
        resize_state["pending_job"] = None
        pending_size = resize_state.get("pending_size")
        if pending_size is None:
            return
        rebuild_main_window_content(
            root_window,
            main_canvas,
            int(pending_size[0]),
            int(pending_size[1]),
            resize_state,
        )

    resize_state["pending_job"] = root_window.after(
        RESIZE_DEBOUNCE_MS,
        apply_pending_resize,
    )


def handle_main_escape_key(root_window: tk.Tk, _event: tk.Event) -> None:
    try:
        if bool(root_window.attributes("-fullscreen")):
            set_window_fullscreen_state(root_window, False)
    except tk.TclError:
        pass


def read_initial_canvas_size(
    root_window: tk.Tk,
    main_canvas: tk.Canvas,
) -> Tuple[int, int]:
    width = int(main_canvas.winfo_width())
    height = int(main_canvas.winfo_height())
    if width <= 1 or height <= 1:
        width = int(root_window.winfo_screenwidth())
        height = int(root_window.winfo_screenheight())
    return width, height


def bind_main_window_events(
    root_window: tk.Tk,
    main_canvas: tk.Canvas,
    resize_state: Dict[str, object],
) -> None:
    def handle_canvas_configure(event: tk.Event) -> None:
        schedule_main_window_resize(
            root_window,
            main_canvas,
            resize_state,
            int(event.width),
            int(event.height),
        )

    main_canvas.bind("<Configure>", handle_canvas_configure)
    root_window.bind(
        "<F11>",
        lambda _event: toggle_main_window_fullscreen(root_window),
    )
    root_window.bind(
        "<Escape>",
        lambda event: handle_main_escape_key(root_window, event),
    )


def build_and_run_main_window() -> None:
    root_window = tk.Tk()
    configure_main_window(root_window)
    initialize_main_state(root_window)

    main_canvas = tk.Canvas(
        root_window,
        bg=COLOR_PROFILE_5["background"],
        highlightthickness=0,
        bd=0,
    )
    main_canvas.pipeline_active_tab_index = 0
    main_canvas.pack(fill="both", expand=True)
    resize_state: Dict[str, object] = {
        "pending_job": None,
        "pending_size": None,
        "last_size": None,
    }
    bind_main_window_events(root_window, main_canvas, resize_state)

    root_window.update_idletasks()
    root_window.update()
    initial_width, initial_height = read_initial_canvas_size(
        root_window,
        main_canvas,
    )
    rebuild_main_window_content(
        root_window,
        main_canvas,
        initial_width,
        initial_height,
        resize_state,
        restore_focus=True,
    )

    def focus_initial_input_entry() -> None:
        entry_widget = get_previous_input_entry(main_canvas)
        if entry_widget is None:
            return
        try:
            entry_widget.focus_force()
            entry_widget.icursor(len(entry_widget.get()))
        except tk.TclError:
            pass

    root_window.after(120, focus_initial_input_entry)
    root_window.mainloop()
