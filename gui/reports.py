import tkinter as tk
from tkinter import ttk

import manager
from gui.rtl import messagebox
from gui.theme import (
    ACCENT, AMBER, BG, BLUE, GREEN, MUTED, SURFACE,
    TEXT, make_card, make_label, make_button
)


class ReportsPage(tk.Frame):
    TYPE_LABELS = {
        "book": "کتاب",
        "article": "مقاله",
        "thesis": "پایان‌نامه",
        "report": "گزارش"
    }
    STATUS_LABELS = {
        "unread": "مطالعه‌نشده",
        "reading": "در حال مطالعه",
        "completed": "تکمیل‌شده",
        "paused": "متوقف‌شده"
    }
    STATUS_COLORS = {
        "unread": BLUE,
        "reading": AMBER,
        "completed": GREEN,
        "paused": MUTED
    }

    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.create_widgets()
        self.refresh_reports()

    def create_widgets(self):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", pady=(0, 16))
        make_label(
            top, "گزارش و تحلیل کتابخانه", size=11,
            color=TEXT, bold=True, bg=BG
        ).pack(side="right")
        make_button(
            top, "↻  به‌روزرسانی", self.refresh_reports, "secondary"
        ).pack(side="left")

        self.summary_frame = tk.Frame(self, bg=BG)
        self.summary_frame.pack(fill="x", pady=(0, 18))

        panels = tk.Frame(self, bg=BG)
        panels.pack(fill="both", expand=True)
        self.type_panel = self._create_panel(panels, "ترکیب منابع")
        self.type_panel.pack(side="right", fill="both", expand=True, padx=(0, 9))
        self.status_panel = self._create_panel(panels, "وضعیت مطالعه")
        self.status_panel.pack(side="right", fill="both", expand=True, padx=(9, 0))

    def _create_panel(self, parent, title):
        card = make_card(parent)
        inner = tk.Frame(card, bg=SURFACE)
        inner.pack(fill="both", expand=True, padx=18, pady=17)
        make_label(
            inner, title, size=11, color=TEXT, bold=True, bg=SURFACE
        ).pack(anchor="e")
        make_label(
            inner, "نمایش تعداد و سهم هر دسته", size=8,
            color=MUTED, bg=SURFACE
        ).pack(anchor="e", pady=(5, 15))
        card.inner = inner
        return card

    def refresh_reports(self):
        try:
            statistics = manager.get_resource_statistics()
        except Exception as error:
            messagebox.showerror(
                "خطا در گزارش‌گیری", f"دریافت آمار انجام نشد:\n{error}",
                parent=self
            )
            return

        type_counts = statistics.get("types", {})
        status_counts = statistics.get("statuses", {})
        total = sum(type_counts.values())
        completed = status_counts.get("completed", 0)
        completion_rate = (completed / total * 100) if total else 0

        for widget in self.summary_frame.winfo_children():
            widget.destroy()
        for panel in (self.type_panel, self.status_panel):
            for widget in panel.inner.winfo_children()[2:]:
                widget.destroy()

        self._summary_card("کل منابع", total, ACCENT, "منبع ثبت‌شده")
        self._summary_card("مطالعه تکمیل‌شده", completed, GREEN, "منبع به پایان رسیده")
        self._summary_card("درصد تکمیل", f"{completion_rate:.0f}%", AMBER, "از کل منابع")

        self._display_statistics(
            self.type_panel.inner, type_counts, self.TYPE_LABELS,
            ACCENT, "Accent.Horizontal.TProgressbar", total
        )

        self._display_statistics(
            self.status_panel.inner, status_counts, self.STATUS_LABELS,
            None, None, total, status_mode=True
        )

        if total == 0:
            make_label(
                self.summary_frame, "با ثبت اولین منبع، گزارش‌های شما در این بخش نمایش داده می‌شوند.",
                size=9, color=MUTED, bg=BG
            ).pack(anchor="e", pady=(0, 10))

    def _summary_card(self, title, value, accent, caption):
        card = make_card(self.summary_frame)
        card.pack(side="right", fill="both", expand=True, padx=(0, 10))
        tk.Frame(card, bg=accent, height=3).pack(fill="x")
        inner = tk.Frame(card, bg=SURFACE, padx=17, pady=14)
        inner.pack(fill="both", expand=True)
        make_label(inner, title, size=9, color=MUTED, bg=SURFACE).pack(anchor="e")
        make_label(inner, str(value), size=22, color=accent, bold=True, bg=SURFACE).pack(anchor="e", pady=(6, 1))
        make_label(inner, caption, size=8, color="#6F8991", bg=SURFACE).pack(anchor="e")

    def _display_statistics(
        self, parent, data, labels, bar_color, bar_style, total,
        status_mode=False
    ):
        for key, label in labels.items():
            count = data.get(key, 0)
            percentage = (count / total * 100) if total else 0
            row = tk.Frame(parent, bg=SURFACE)
            row.pack(fill="x", pady=10)

            header = tk.Frame(row, bg=SURFACE)
            header.pack(fill="x")
            accent = self.STATUS_COLORS[key] if status_mode else bar_color
            make_label(
                header, f"{label}  ·  {count}", size=9,
                color=TEXT, bg=SURFACE
            ).pack(side="right")
            make_label(
                header, f"{percentage:.0f}%", size=8,
                color=accent or ACCENT, bg=SURFACE
            ).pack(side="left")

            style_name = bar_style
            if status_mode:
                style_name = {
                    "unread": "Blue.Horizontal.TProgressbar",
                    "reading": "Amber.Horizontal.TProgressbar",
                    "completed": "Accent.Horizontal.TProgressbar",
                    "paused": "Blue.Horizontal.TProgressbar"
                }[key]
            progress = ttk.Progressbar(
                row, maximum=100, value=percentage, style=style_name
            )
            progress.pack(fill="x", pady=(8, 0))
