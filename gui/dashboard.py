import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import database
import manager
from gui.notes import NotesPage
from gui.rtl import display_rtl
from gui.reports import ReportsPage
from gui.resources import ResourcesPage
from gui.theme import (
    ACCENT, AMBER, BG, BLUE, GREEN, MUTED, SIDEBAR, SURFACE,
    SURFACE_2, SURFACE_3, TEXT, FONT, make_button, make_card,
    make_label, setup_styles
)


class ResearchYarApp(tk.Tk):
    """Main window for the ResearchYar desktop application."""

    PAGE_DESCRIPTIONS = {
        "داشبورد": "نمای کلی فعالیت‌های پژوهشی شما",
        "مدیریت منابع": "ثبت، ویرایش و سامان‌دهی منابع علمی",
        "یادداشت‌ها": "یادداشت‌های متصل به منابع مطالعاتی",
        "گزارش‌ها": "آمار و نمای تحلیلی کتابخانه پژوهشی"
    }

    NAV_ITEMS = [
        ("داشبورد", "◈"),
        ("مدیریت منابع", "▤"),
        ("یادداشت‌ها", "▧"),
        ("گزارش‌ها", "▥")
    ]

    def __init__(self):
        super().__init__()

        self.title(display_rtl("پژوهش‌یار | مدیریت پژوهش"))
        self._set_app_icon()
        self.geometry("1280x820")
        self.minsize(1020, 700)
        self.configure(bg=BG)

        self.nav_buttons = {}
        self.current_page = None
        self.style = setup_styles(self)

        self.create_layout()
        self.show_page("داشبورد")

    def _set_app_icon(self):
        """Load the bundled application icon when available."""
        base_dir = Path(
            getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)
        )
        icon_path = base_dir / "assets" / "icon.ico"
        if icon_path.exists():
            try:
                self.iconbitmap(default=str(icon_path))
            except tk.TclError:
                # Some Linux window managers do not support .ico files.
                pass

    def create_layout(self):
        self.main_frame = tk.Frame(self, bg=BG)
        self.main_frame.pack(fill="both", expand=True)

        self.create_sidebar()

        self.content_frame = tk.Frame(self.main_frame, bg=BG)
        self.content_frame.pack(
            side="right", fill="both", expand=True,
            padx=(28, 32), pady=(22, 24)
        )

    def create_sidebar(self):
        sidebar = tk.Frame(self.main_frame, bg=SIDEBAR, width=248)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)
        self.sidebar = sidebar

        brand = tk.Frame(sidebar, bg=SIDEBAR)
        brand.pack(fill="x", padx=22, pady=(30, 28))

        mark = tk.Frame(brand, bg="#174B4B", width=48, height=48)
        mark.pack(side="right", padx=(0, 12))
        mark.pack_propagate(False)
        make_label(
            mark, "پ", size=24, color=ACCENT, bold=True, bg="#174B4B"
        ).pack(expand=True)

        brand_text = tk.Frame(brand, bg=SIDEBAR)
        brand_text.pack(side="right", fill="x", expand=True)
        make_label(
            brand_text, "پژوهش‌یار", size=17, color=TEXT, bold=True,
            bg=SIDEBAR, anchor="e"
        ).pack(anchor="e")
        make_label(
            brand_text, "RESEARCH WORKSPACE", size=7, color=MUTED,
            bg=SIDEBAR, anchor="e"
        ).pack(anchor="e", pady=(4, 0))

        divider = tk.Frame(sidebar, bg="#233943", height=1)
        divider.pack(fill="x", padx=20, pady=(0, 23))

        make_label(
            sidebar, "فضای کاری", size=8, color="#6F8991", bold=True,
            bg=SIDEBAR, anchor="e"
        ).pack(fill="x", padx=25, pady=(0, 10))

        for page_name, symbol in self.NAV_ITEMS:
            self._create_nav_item(sidebar, page_name, symbol)

        footer = tk.Frame(sidebar, bg=SIDEBAR)
        footer.pack(side="bottom", fill="x", padx=22, pady=22)
        tk.Frame(footer, bg="#233943", height=1).pack(fill="x", pady=(0, 14))
        make_label(
            footer, "نسخه ۱.۰.۰", size=9, color=MUTED,
            bg=SIDEBAR, anchor="e"
        ).pack(anchor="e")
        make_label(
            footer, "محیط آفلاین مدیریت منابع علمی", size=8,
            color="#607A82", bg=SIDEBAR, anchor="e"
        ).pack(anchor="e", pady=(5, 0))

    def _create_nav_item(self, parent, page_name, symbol):
        item = tk.Frame(parent, bg=SIDEBAR, height=48)
        item.pack(fill="x", padx=13, pady=3)
        item.pack_propagate(False)

        indicator = tk.Frame(item, bg=SIDEBAR, width=3)
        indicator.pack(side="right", fill="y")

        button = tk.Button(
            item,
            text=display_rtl(f"{symbol}     {page_name}"),
            command=lambda name=page_name: self.show_page(name),
            bg=SIDEBAR,
            fg=MUTED,
            activebackground=SURFACE_3,
            activeforeground=TEXT,
            font=(FONT, 10),
            relief="flat",
            bd=0,
            anchor="e",
            padx=17,
            cursor="hand2",
            highlightthickness=0
        )
        button.pack(side="right", fill="both", expand=True)
        button.bind(
            "<Enter>",
            lambda _event, b=button, n=page_name: self._nav_hover(b, n, True)
        )
        button.bind(
            "<Leave>",
            lambda _event, b=button, n=page_name: self._nav_hover(b, n, False)
        )
        self.nav_buttons[page_name] = (item, indicator, button)

    def _nav_hover(self, button, page_name, entering):
        if page_name == self.current_page:
            return
        button.configure(bg=SURFACE_2 if entering else SIDEBAR)

    def _set_active_nav(self, page_name):
        self.current_page = page_name
        for name, (item, indicator, button) in self.nav_buttons.items():
            active = name == page_name
            item.configure(bg="#17343A" if active else SIDEBAR)
            indicator.configure(bg=ACCENT if active else SIDEBAR)
            button.configure(
                bg="#17343A" if active else SIDEBAR,
                fg=TEXT if active else MUTED,
                font=(FONT, 10, "bold" if active else "normal")
            )

    def create_header(self, page_name):
        header = tk.Frame(self.content_frame, bg=BG)
        header.pack(fill="x", pady=(0, 22))

        title_block = tk.Frame(header, bg=BG)
        title_block.pack(side="right", fill="x", expand=True)
        make_label(
            title_block, page_name, size=19, color=TEXT, bold=True, bg=BG
        ).pack(anchor="e")
        make_label(
            title_block,
            self.PAGE_DESCRIPTIONS.get(page_name, ""),
            size=9, color=MUTED, bg=BG
        ).pack(anchor="e", pady=(6, 0))

        status = tk.Frame(
            header, bg=SURFACE, highlightthickness=1,
            highlightbackground="#28424B", padx=13, pady=8
        )
        status.pack(side="left", anchor="n", pady=4)
        dot = tk.Label(status, text="●", bg=SURFACE, fg=GREEN, font=(FONT, 8))
        dot.pack(side="right", padx=(0, 7))
        make_label(
            status, "ذخیره‌سازی محلی فعال", size=8,
            color=MUTED, bg=SURFACE
        ).pack(side="right")

    def _new_page_body(self):
        body = tk.Frame(self.content_frame, bg=BG)
        body.pack(fill="both", expand=True)
        return body

    def show_page(self, page_name):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        self._set_active_nav(page_name)
        self.create_header(page_name)
        body = self._new_page_body()

        if page_name == "داشبورد":
            self.create_dashboard(body)
        elif page_name == "مدیریت منابع":
            ResourcesPage(body).pack(fill="both", expand=True)
        elif page_name == "یادداشت‌ها":
            NotesPage(body).pack(fill="both", expand=True)
        elif page_name == "گزارش‌ها":
            ReportsPage(body).pack(fill="both", expand=True)

    def create_dashboard(self, parent):
        try:
            stats = manager.get_resource_statistics()
            resources_count = sum(stats["types"].values())
            notes_count = manager.get_notes_count()
            completed_count = stats["statuses"].get("completed", 0)
            reading_count = stats["statuses"].get("reading", 0)
        except Exception as error:
            make_label(
                parent, f"دریافت اطلاعات با خطا مواجه شد: {error}",
                color="#FFB7BC", bg=BG, anchor="e", justify="right"
            ).pack(fill="x", pady=20)
            return

        # Welcome panel
        hero = make_card(parent, bg="#15343A", highlightbackground="#24535A")
        hero.pack(fill="x", pady=(0, 20))
        hero_inner = tk.Frame(hero, bg="#15343A")
        hero_inner.pack(fill="x", padx=24, pady=22)

        hero_copy = tk.Frame(hero_inner, bg="#15343A")
        hero_copy.pack(side="right", fill="x", expand=True)
        make_label(
            hero_copy, "پژوهش منظم، از یک قدم کوچک شروع می‌شود", size=15,
            color="#E9FFFF", bold=True, bg="#15343A"
        ).pack(anchor="e")
        make_label(
            hero_copy,
            "منابع علمی را یک‌جا نگه دارید، یادداشت‌های خود را پیوند دهید "
            "و روند مطالعه را دنبال کنید.",
            size=9, color="#A9C7CA", bg="#15343A", justify="right", wraplength=620
        ).pack(anchor="e", pady=(8, 0))

        hero_tag = tk.Frame(hero_inner, bg="#1A4A4D", padx=15, pady=10)
        hero_tag.pack(side="left", padx=(0, 8))
        make_label(
            hero_tag, "فضای پژوهشی شما", size=9, color=ACCENT,
            bold=True, bg="#1A4A4D"
        ).pack()

        # Statistic cards
        make_label(
            parent, "نمای کلی کتابخانه", size=11, color=TEXT,
            bold=True, bg=BG
        ).pack(anchor="e", pady=(1, 12))

        cards = tk.Frame(parent, bg=BG)
        cards.pack(fill="x", pady=(0, 21))
        self._create_stat_card(cards, "مجموع منابع", resources_count, ACCENT, "منابع ثبت‌شده")
        self._create_stat_card(cards, "یادداشت‌ها", notes_count, BLUE, "یادداشت‌های پژوهشی")
        self._create_stat_card(cards, "تکمیل‌شده", completed_count, GREEN, "مطالعه به پایان رسیده")
        self._create_stat_card(cards, "در حال مطالعه", reading_count, AMBER, "در جریان مطالعه")

        lower = tk.Frame(parent, bg=BG)
        lower.pack(fill="both", expand=True)

        self._create_progress_panel(lower, stats["statuses"]).pack(
            side="right", fill="both", expand=True, padx=(0, 10)
        )
        self._create_quick_panel(lower).pack(
            side="right", fill="both", expand=True, padx=(10, 0)
        )

    def _create_stat_card(self, parent, title, value, accent, caption):
        card = make_card(parent)
        card.pack(side="right", fill="both", expand=True, padx=(0, 10))
        tk.Frame(card, bg=accent, height=3).pack(fill="x")
        inner = tk.Frame(card, bg=SURFACE)
        inner.pack(fill="both", padx=17, pady=14)
        make_label(inner, title, size=9, color=MUTED, bg=SURFACE).pack(anchor="e")
        make_label(inner, str(value), size=23, color=accent, bold=True, bg=SURFACE).pack(anchor="e", pady=(7, 2))
        make_label(inner, caption, size=8, color="#6F8991", bg=SURFACE).pack(anchor="e")

    def _create_progress_panel(self, parent, statuses):
        panel = make_card(parent)
        inner = tk.Frame(panel, bg=SURFACE)
        inner.pack(fill="both", expand=True, padx=20, pady=18)

        make_label(inner, "وضعیت مطالعه", size=11, color=TEXT, bold=True, bg=SURFACE).pack(anchor="e")
        make_label(
            inner, "توزیع منابع بر اساس مرحله مطالعه", size=8,
            color=MUTED, bg=SURFACE
        ).pack(anchor="e", pady=(5, 17))

        labels = [
            ("unread", "مطالعه‌نشده", BLUE, "Blue.Horizontal.TProgressbar"),
            ("reading", "در حال مطالعه", AMBER, "Amber.Horizontal.TProgressbar"),
            ("completed", "تکمیل‌شده", GREEN, "Accent.Horizontal.TProgressbar"),
            ("paused", "متوقف‌شده", MUTED, "Blue.Horizontal.TProgressbar")
        ]
        total = sum(statuses.values())
        for key, label, color, style_name in labels:
            count = statuses.get(key, 0)
            row = tk.Frame(inner, bg=SURFACE)
            row.pack(fill="x", pady=7)
            make_label(
                row, f"{label}  ·  {count}", size=9,
                color=TEXT, bg=SURFACE
            ).pack(anchor="e")
            progress = ttk.Progressbar(
                row, maximum=100,
                value=(count / total * 100) if total else 0,
                style=style_name
            )
            progress.pack(fill="x", pady=(7, 0))
        return panel

    def _create_quick_panel(self, parent):
        panel = make_card(parent)
        inner = tk.Frame(panel, bg=SURFACE)
        inner.pack(fill="both", expand=True, padx=20, pady=18)

        make_label(inner, "دسترسی سریع", size=11, color=TEXT, bold=True, bg=SURFACE).pack(anchor="e")
        make_label(
            inner, "کار بعدی خود را مستقیماً انتخاب کنید", size=8,
            color=MUTED, bg=SURFACE
        ).pack(anchor="e", pady=(5, 15))

        make_button(
            inner, "+  ثبت منبع علمی جدید",
            lambda: self.show_page("مدیریت منابع"), "primary"
        ).pack(fill="x", pady=5)
        make_button(
            inner, "▧  رفتن به یادداشت‌ها",
            lambda: self.show_page("یادداشت‌ها"), "secondary"
        ).pack(fill="x", pady=5)
        make_button(
            inner, "▥  مشاهده گزارش‌ها",
            lambda: self.show_page("گزارش‌ها"), "secondary"
        ).pack(fill="x", pady=5)
        return panel


if __name__ == "__main__":
    database.initialize_database()
    app = ResearchYarApp()
    app.mainloop()
