"""Shared visual system for ResearchYar's Tkinter interface."""

import tkinter as tk
from tkinter import ttk

from gui.rtl import display_rtl


BG = "#0D171D"
SIDEBAR = "#101F27"
SURFACE = "#162832"
SURFACE_2 = "#1B303A"
SURFACE_3 = "#223B45"
BORDER = "#29434D"
ACCENT = "#24C7B7"
ACCENT_HOVER = "#35D8C8"
TEXT = "#EDF5F6"
MUTED = "#91A8AE"
BLUE = "#6DAFE0"
AMBER = "#E5B75F"
RED = "#E2767C"
GREEN = "#64C99B"
FONT = "Tahoma"


def setup_styles(root):
    """Configure a consistent dark theme for all ttk widgets."""
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure("TFrame", background=BG)
    style.configure("Surface.TFrame", background=SURFACE)
    style.configure("TLabel", background=BG, foreground=TEXT, font=(FONT, 10))
    style.configure(
        "Title.TLabel", background=BG, foreground=TEXT,
        font=(FONT, 18, "bold")
    )
    style.configure(
        "Subtitle.TLabel", background=BG, foreground=MUTED,
        font=(FONT, 9)
    )

    style.configure(
        "TButton", font=(FONT, 9), padding=(13, 9),
        background=SURFACE_3, foreground=TEXT, borderwidth=0
    )
    style.map(
        "TButton",
        background=[("disabled", SURFACE), ("pressed", ACCENT), ("active", BORDER)],
        foreground=[("disabled", MUTED), ("pressed", BG)]
    )
    style.configure(
        "Accent.TButton", font=(FONT, 9, "bold"), padding=(14, 10),
        background=ACCENT, foreground=BG
    )
    style.map(
        "Accent.TButton",
        background=[("disabled", SURFACE_3), ("pressed", ACCENT_HOVER), ("active", ACCENT_HOVER)],
        foreground=[("disabled", MUTED), ("pressed", BG), ("active", BG)]
    )
    style.configure(
        "Danger.TButton", font=(FONT, 9), padding=(13, 9),
        background="#533039", foreground="#FFDDE0"
    )
    style.map(
        "Danger.TButton",
        background=[("pressed", RED), ("active", "#68404A")],
        foreground=[("pressed", BG)]
    )

    style.configure(
        "Treeview",
        background=SURFACE,
        fieldbackground=SURFACE,
        foreground=TEXT,
        rowheight=38,
        borderwidth=0,
        relief="flat",
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        font=(FONT, 9)
    )
    style.configure(
        "Treeview.Heading",
        background=SURFACE_3,
        foreground=TEXT,
        font=(FONT, 9, "bold"),
        padding=(10, 11),
        relief="flat"
    )
    style.map(
        "Treeview",
        background=[("selected", "#176E6B")],
        foreground=[("selected", "#FFFFFF")]
    )
    style.map(
        "Treeview.Heading",
        background=[("active", BORDER)]
    )

    style.configure(
        "TEntry",
        fieldbackground=SURFACE_2,
        foreground=TEXT,
        insertcolor=TEXT,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        padding=9
    )
    style.configure(
        "TCombobox",
        fieldbackground=SURFACE_2,
        background=SURFACE_3,
        foreground=TEXT,
        arrowcolor=ACCENT,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        padding=8
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", SURFACE_2)],
        foreground=[("readonly", TEXT)],
        selectbackground=[("readonly", SURFACE_2)],
        selectforeground=[("readonly", TEXT)]
    )

    style.configure(
        "Accent.Horizontal.TProgressbar",
        troughcolor=SURFACE_3,
        background=ACCENT,
        bordercolor=SURFACE_3,
        lightcolor=ACCENT,
        darkcolor=ACCENT,
        thickness=9
    )
    style.configure(
        "Blue.Horizontal.TProgressbar",
        troughcolor=SURFACE_3,
        background=BLUE,
        bordercolor=SURFACE_3,
        lightcolor=BLUE,
        darkcolor=BLUE,
        thickness=9
    )
    style.configure(
        "Amber.Horizontal.TProgressbar",
        troughcolor=SURFACE_3,
        background=AMBER,
        bordercolor=SURFACE_3,
        lightcolor=AMBER,
        darkcolor=AMBER,
        thickness=9
    )
    style.configure(
        "Vertical.TScrollbar",
        background=SURFACE_3,
        troughcolor=SURFACE,
        bordercolor=SURFACE,
        arrowcolor=MUTED,
        relief="flat",
        width=11
    )

    return style


def make_button(parent, text, command, variant="secondary", **kwargs):
    """Create a flat Tk button with consistent padding and hover feedback."""
    variants = {
        "primary": (ACCENT, BG, ACCENT_HOVER),
        "secondary": (SURFACE_3, TEXT, BORDER),
        "danger": ("#533039", "#FFDDE0", "#68404A"),
        "quiet": (SURFACE, MUTED, SURFACE_3),
    }
    background, foreground, hover = variants.get(variant, variants["secondary"])
    button = tk.Button(
        parent,
        text=display_rtl(text),
        command=command,
        bg=background,
        fg=foreground,
        activebackground=hover,
        activeforeground=foreground,
        disabledforeground=MUTED,
        font=(FONT, 9, "bold" if variant == "primary" else "normal"),
        relief="flat",
        bd=0,
        padx=14,
        pady=9,
        cursor="hand2",
        highlightthickness=0,
        **kwargs
    )
    button.bind("<Enter>", lambda _event: button.configure(bg=hover))
    button.bind("<Leave>", lambda _event: button.configure(bg=background))
    return button


def make_card(parent, **kwargs):
    """Create a softly bordered card frame."""
    options = {
        "bg": SURFACE,
        "bd": 0,
        "highlightthickness": 1,
        "highlightbackground": BORDER,
        "highlightcolor": BORDER,
    }
    options.update(kwargs)
    return tk.Frame(parent, **options)


def make_label(parent, text, size=10, color=TEXT, bold=False, **kwargs):
    # Tk has no native paragraph direction; align Persian labels to the right
    # by default, while preserving any explicit center/left alignment.
    kwargs.setdefault("justify", "right")
    kwargs.setdefault(
        "anchor", "center" if kwargs.get("justify") == "center" else "e"
    )
    return tk.Label(
        parent,
        text=display_rtl(text),
        bg=kwargs.pop("bg", BG),
        fg=color,
        font=(FONT, size, "bold" if bold else "normal"),
        **kwargs
    )
