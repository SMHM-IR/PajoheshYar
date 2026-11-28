"""Persian/Arabic text support for classic Tkinter widgets.

Tkinter widgets do not provide complete Arabic shaping and Unicode BiDi
layout on every platform. This module uses arabic-reshaper for contextual
letter forms and python-bidi for the Unicode bidirectional algorithm.
The database and application logic always keep the original logical text.
"""

from __future__ import annotations

from functools import lru_cache
import unicodedata
import tkinter.messagebox as tk_messagebox

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except ImportError as error:  # Give a useful setup message instead of a vague traceback.
    raise ModuleNotFoundError(
        "برای نمایش صحیح فارسی، وابستگی‌های رابط کاربری نصب نشده‌اند.\n"
        "در پوشه اصلی پروژه این دستور را اجرا کنید:\n"
        "python -m pip install -r requirements.txt"
    ) from error


_RESHAPER = arabic_reshaper.ArabicReshaper(
    configuration={
        # Preserve optional diacritics while positioning them for RTL display.
        "delete_harakat": False,
        "shift_harakat_position": True,
        "support_ligatures": True,
        "support_zwj": True,
    }
)


def _contains_rtl(text: str) -> bool:
    """Check whether a string contains a character with RTL directionality."""
    return any(unicodedata.bidirectional(char) in {"R", "AL"} for char in text)


@lru_cache(maxsize=8192)
def display_rtl(value) -> str:
    """Return a visual-order string suitable for classic Tkinter controls.

    Call this only for display. Never store its result in SQLite or use it as
    the editable/source value. Latin words, URLs and number runs are kept in
    their proper left-to-right order by the Unicode BiDi algorithm.
    """
    text = str(value)
    if not text or not _contains_rtl(text):
        return text

    # Process each line independently so line breaks keep their positions.
    rendered_lines = []
    for line in text.split("\n"):
        if not _contains_rtl(line):
            rendered_lines.append(line)
            continue

        shaped = _RESHAPER.reshape(line)
        rendered_lines.append(get_display(shaped, base_dir="R"))

    return "\n".join(rendered_lines)


class RtlEntry:
    """Factory for a right-aligned ttk.Entry with shaped unfocused text.

    Text is kept logical while the user edits it. On focus loss it is shaped
    for display; on focus gain the original logical value is restored.
    """

    def __new__(cls, parent, **kwargs):
        from tkinter import ttk

        kwargs.setdefault("justify", "right")

        class _Entry(ttk.Entry):
            def __init__(self, master, **options):
                super().__init__(master, **options)
                self._logical_value = ""
                self._display_is_shaped = False
                self.bind("<FocusOut>", self._render_visual, add="+")
                self.bind("<FocusIn>", self._restore_logical, add="+")

            def set_value(self, value):
                self._logical_value = str(value or "")
                self._display_is_shaped = False
                self.delete(0, "end")
                self.insert(0, self._logical_value)
                self._render_visual()

            def get_value(self):
                if self._display_is_shaped:
                    return self._logical_value
                return self.get()

            def _render_visual(self, _event=None):
                if self._display_is_shaped:
                    return
                logical = self.get()
                self._logical_value = logical
                visual = display_rtl(logical)
                if visual != logical:
                    self.delete(0, "end")
                    self.insert(0, visual)
                    self._display_is_shaped = True

            def _restore_logical(self, _event=None):
                if self._display_is_shaped:
                    self.delete(0, "end")
                    self.insert(0, self._logical_value)
                    self._display_is_shaped = False

        return _Entry(parent, **kwargs)


class RtlText:
    """Factory for a right-aligned tk.Text editor with shaped unfocused text."""

    def __new__(cls, parent, **kwargs):
        import tkinter as tk

        class _Text(tk.Text):
            def __init__(self, master, **options):
                super().__init__(master, **options)
                self._logical_value = ""
                self._display_is_shaped = False
                self.tag_configure("rtl", justify="right")
                self.bind("<FocusOut>", self._render_visual, add="+")
                self.bind("<FocusIn>", self._restore_logical, add="+")

            def set_value(self, value):
                self._logical_value = str(value or "")
                self._display_is_shaped = False
                self._replace_text(self._logical_value)
                self._render_visual()

            def get_logical_text(self):
                if self._display_is_shaped:
                    return self._logical_value
                return self.get("1.0", "end-1c")

            def _replace_text(self, text):
                self.delete("1.0", "end")
                self.insert("1.0", text)
                self.tag_add("rtl", "1.0", "end-1c")

            def _render_visual(self, _event=None):
                if self._display_is_shaped:
                    return
                logical = self.get("1.0", "end-1c")
                self._logical_value = logical
                visual = display_rtl(logical)
                if visual != logical:
                    self._replace_text(visual)
                    self._display_is_shaped = True

            def _restore_logical(self, _event=None):
                if self._display_is_shaped:
                    self._replace_text(self._logical_value)
                    self._display_is_shaped = False

        return _Text(parent, **kwargs)


class _RtlMessagebox:
    """Messagebox proxy that shapes Persian titles and messages for display."""

    def __getattr__(self, name):
        method = getattr(tk_messagebox, name)

        def wrapped(title="", message="", *args, **kwargs):
            return method(display_rtl(title), display_rtl(message), *args, **kwargs)

        return wrapped


messagebox = _RtlMessagebox()
