import tkinter as tk
from tkinter import ttk

import manager
from exporter import export_resources_to_csv
from gui.rtl import RtlEntry, display_rtl, messagebox
from models import Resource
from gui.theme import (
    BG, MUTED, SURFACE, SURFACE_2, TEXT, FONT,
    make_button, make_card, make_label
)


class ResourcesPage(tk.Frame):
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
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.resources = {}
        self.create_widgets()
        self.refresh_resources()

    def create_widgets(self):
        toolbar = tk.Frame(self, bg=BG)
        toolbar.pack(fill="x", pady=(0, 17))

        actions = tk.Frame(toolbar, bg=BG)
        actions.pack(side="right")
        make_button(
            actions, "+  افزودن منبع", self.add_resource, "primary"
        ).pack(side="right", padx=(0, 7))
        make_button(
            actions, "ویرایش", self.edit_resource, "secondary"
        ).pack(side="right", padx=4)
        make_button(
            actions, "حذف", self.delete_resource, "danger"
        ).pack(side="right", padx=4)

        utilities = tk.Frame(toolbar, bg=BG)
        utilities.pack(side="left")
        make_button(
            utilities, "خروجی CSV", lambda: export_resources_to_csv(self), "secondary"
        ).pack(side="left", padx=4)
        make_button(
            utilities, "↻  نوسازی", self.refresh_resources, "quiet"
        ).pack(side="left", padx=4)

        heading = tk.Frame(self, bg=BG)
        heading.pack(fill="x", pady=(0, 10))
        make_label(
            heading, "فهرست منابع علمی", size=11,
            color=TEXT, bold=True, bg=BG
        ).pack(side="right")
        self.count_label = make_label(
            heading, "۰ منبع", size=8, color=MUTED, bg=BG
        )
        self.count_label.pack(side="left")

        table_card = make_card(self)
        table_card.pack(fill="both", expand=True)
        table_inner = tk.Frame(table_card, bg=SURFACE)
        table_inner.pack(fill="both", expand=True, padx=1, pady=1)

        columns = ("id", "title", "author", "year", "type", "status")
        self.tree = ttk.Treeview(
            table_inner,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = {
            "id": "شناسه",
            "title": "عنوان منبع",
            "author": "نویسنده",
            "year": "سال انتشار",
            "type": "نوع منبع",
            "status": "وضعیت مطالعه"
        }
        widths = {
            "id": 65,
            "title": 300,
            "author": 175,
            "year": 95,
            "type": 125,
            "status": 145
        }
        for column in columns:
            self.tree.heading(column, text=display_rtl(headings[column]), anchor="e")
            self.tree.column(
                column,
                width=widths[column],
                minwidth=55 if column == "id" else 90,
                anchor="e",
                stretch=column == "title"
            )

        self.tree.tag_configure("odd", background=SURFACE)
        self.tree.tag_configure("even", background=SURFACE_2)

        scrollbar = tk.Scrollbar(
            table_inner,
            orient="vertical",
            command=self.tree.yview,
            bg="#223B45",
            activebackground="#35D8C8",
            troughcolor="#162832",
            highlightthickness=0,
            bd=0,
            relief="flat",
            width=12
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="left", fill="y")
        self.tree.pack(side="right", fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _event: self.edit_resource())

        self.empty_label = make_label(
            table_inner,
            "هنوز منبعی ثبت نشده است\nبرای شروع، یک منبع علمی جدید اضافه کنید.",
            size=10, color=MUTED, bg=SURFACE, justify="center"
        )
        self.empty_label.place(relx=0.5, rely=0.5, anchor="center")

        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", pady=(10, 0))
        make_label(
            footer, "برای ویرایش سریع، روی ردیف منبع دوبار کلیک کنید.",
            size=8, color="#6F8991", bg=BG
        ).pack(anchor="e")

    def refresh_resources(self):
        try:
            resources = manager.get_resources()
        except Exception as error:
            messagebox.showerror(
                "خطا در دریافت منابع",
                f"امکان دریافت اطلاعات وجود ندارد:\n{error}",
                parent=self
            )
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.resources = {}
        for index, resource in enumerate(resources):
            self.resources[resource.resource_id] = resource
            self.tree.insert(
                "", "end", iid=str(resource.resource_id),
                values=(
                    resource.resource_id,
                    display_rtl(resource.title),
                    display_rtl(resource.author or "—"),
                    resource.year_of_publication or "—",
                    display_rtl(self.TYPE_LABELS.get(resource.source_type, resource.source_type)),
                    display_rtl(self.STATUS_LABELS.get(resource.study_status, resource.study_status))
                ),
                tags=("even" if index % 2 else "odd",)
            )

        self.count_label.configure(text=display_rtl(f"{len(resources)} منبع"))
        if resources:
            self.empty_label.place_forget()
        else:
            self.empty_label.place(relx=0.5, rely=0.5, anchor="center")

    def get_selected_resource(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "انتخاب منبع", "ابتدا یک منبع را از جدول انتخاب کنید.",
                parent=self
            )
            return None
        return self.resources.get(int(selected[0]))

    def add_resource(self):
        self.open_resource_form()

    def edit_resource(self):
        resource = self.get_selected_resource()
        if resource is not None:
            self.open_resource_form(resource)

    def delete_resource(self):
        resource = self.get_selected_resource()
        if resource is None:
            return

        confirm = messagebox.askyesno(
            "حذف منبع",
            f"آیا از حذف منبع «{resource.title}» مطمئن هستید؟\n"
            "یادداشت‌های وابسته به این منبع نیز حذف می‌شوند.",
            parent=self
        )
        if not confirm:
            return

        try:
            result = manager.delete_resource(resource.resource_id)
            if result:
                self.refresh_resources()
                messagebox.showinfo(
                    "انجام شد", "منبع با موفقیت حذف شد.", parent=self
                )
            else:
                messagebox.showerror(
                    "حذف ناموفق", "منبعی برای حذف پیدا نشد.", parent=self
                )
        except Exception as error:
            messagebox.showerror(
                "خطا در حذف", f"حذف منبع انجام نشد:\n{error}", parent=self
            )

    def open_resource_form(self, resource=None):
        is_edit = resource is not None
        window = tk.Toplevel(self)
        window.title(display_rtl("ویرایش منبع" if is_edit else "افزودن منبع جدید"))
        window.geometry("570x610")
        window.minsize(520, 570)
        window.configure(bg=BG)
        window.transient(self.winfo_toplevel())
        window.grab_set()

        header = tk.Frame(window, bg="#15343A", padx=25, pady=21)
        header.pack(fill="x")
        make_label(
            header,
            "ویرایش اطلاعات منبع" if is_edit else "ثبت منبع علمی جدید",
            size=15, color="#E9FFFF", bold=True, bg="#15343A"
        ).pack(anchor="e")
        make_label(
            header, "اطلاعات کتاب‌شناختی را وارد کنید.",
            size=9, color="#A9C7CA", bg="#15343A"
        ).pack(anchor="e", pady=(6, 0))

        form_card = make_card(window)
        form_card.pack(fill="both", expand=True, padx=22, pady=20)
        form = tk.Frame(form_card, bg=SURFACE)
        form.pack(fill="both", expand=True, padx=22, pady=20)

        type_keys = list(self.TYPE_LABELS)
        status_keys = list(self.STATUS_LABELS)
        type_values = [display_rtl(self.TYPE_LABELS[key]) for key in type_keys]
        status_values = [display_rtl(self.STATUS_LABELS[key]) for key in status_keys]

        def add_field(label_text, initial_value, row, hint=None):
            make_label(
                form, label_text, size=9, color=TEXT, bg=SURFACE
            ).grid(row=row, column=1, sticky="e", pady=(10, 4), padx=(12, 0))
            entry = RtlEntry(
                form, justify="right", font=(FONT, 10), width=30
            )
            entry.set_value(initial_value)
            entry.grid(row=row, column=0, sticky="ew", pady=(10, 4), ipady=2)
            if hint:
                make_label(
                    form, hint, size=7, color=MUTED, bg=SURFACE
                ).grid(row=row + 1, column=0, columnspan=2, sticky="e")
            return entry

        form.columnconfigure(0, weight=1)
        title_entry = add_field(
            "عنوان منبع *", resource.title if is_edit else "", 0,
            "عنوان نمی‌تواند خالی باشد."
        )
        author_entry = add_field(
            "نام نویسنده", (resource.author or "") if is_edit else "", 2,
            "در صورت نامشخص بودن، خالی بگذارید."
        )
        year_entry = add_field(
            "سال انتشار", str(resource.year_of_publication)
            if is_edit and resource.year_of_publication is not None else "", 4,
            "عدد بین ۱۰۰۰ تا ۲۱۰۰؛ اختیاری"
        )

        make_label(
            form, "نوع منبع", size=9, color=TEXT, bg=SURFACE
        ).grid(row=6, column=1, sticky="e", pady=10, padx=(12, 0))
        type_combo = ttk.Combobox(
            form, state="readonly", justify="right", values=type_values
        )
        type_combo.grid(row=6, column=0, sticky="ew", pady=10)
        type_combo.current(type_keys.index(resource.source_type) if is_edit else 0)

        make_label(
            form, "وضعیت مطالعه", size=9, color=TEXT, bg=SURFACE
        ).grid(row=7, column=1, sticky="e", pady=10, padx=(12, 0))
        status_combo = ttk.Combobox(
            form, state="readonly", justify="right", values=status_values
        )
        status_combo.grid(row=7, column=0, sticky="ew", pady=10)
        status_combo.current(status_keys.index(resource.study_status) if is_edit else 0)

        buttons = tk.Frame(window, bg=BG)
        buttons.pack(fill="x", padx=22, pady=(0, 20))

        def save_resource():
            title = title_entry.get_value().strip()
            author = author_entry.get_value().strip() or None
            year_text = year_entry.get_value().strip()

            if not title:
                messagebox.showwarning(
                    "عنوان نامعتبر", "عنوان منبع نمی‌تواند خالی باشد.", parent=window
                )
                title_entry.focus_set()
                return

            if year_text:
                try:
                    year = int(year_text)
                    if not 1000 <= year <= 2100:
                        raise ValueError
                except ValueError:
                    messagebox.showwarning(
                        "سال نامعتبر",
                        "سال انتشار باید عددی بین ۱۰۰۰ تا ۲۱۰۰ باشد.",
                        parent=window
                    )
                    return
            else:
                year = None

            type_index = type_combo.current()
            status_index = status_combo.current()
            if type_index < 0 or status_index < 0:
                messagebox.showwarning(
                    "اطلاعات ناقص", "نوع منبع و وضعیت مطالعه را انتخاب کنید.", parent=window
                )
                return
            source_type = type_keys[type_index]
            study_status = status_keys[status_index]

            try:
                if is_edit:
                    updated_resource = Resource(
                        resource_id=resource.resource_id,
                        title=title,
                        author=author,
                        year_of_publication=year,
                        source_type=source_type,
                        study_status=study_status
                    )
                    result = manager.update_resource(updated_resource)
                else:
                    result = manager.add_resource(
                        title=title,
                        author=author,
                        year_of_publication=year,
                        source_type=source_type,
                        study_status=study_status
                    )

                if result:
                    window.destroy()
                    self.refresh_resources()
                    messagebox.showinfo(
                        "ذخیره موفق", "اطلاعات منبع با موفقیت ذخیره شد.", parent=self
                    )
                else:
                    messagebox.showerror(
                        "ذخیره ناموفق", "تغییری در پایگاه داده ثبت نشد.", parent=window
                    )
            except Exception as error:
                messagebox.showerror(
                    "خطا در ذخیره اطلاعات", f"عملیات ذخیره انجام نشد:\n{error}",
                    parent=window
                )

        make_button(buttons, "انصراف", window.destroy, "quiet").pack(side="left")
        make_button(buttons, "ذخیره اطلاعات", save_resource, "primary").pack(side="left", padx=8)
        title_entry.focus_set()
