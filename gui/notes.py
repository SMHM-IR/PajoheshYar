import tkinter as tk
from tkinter import ttk

import manager
from gui.rtl import RtlText, display_rtl, messagebox
from gui.theme import (
    BG, MUTED, SURFACE, SURFACE_2, TEXT, FONT,
    make_button, make_card, make_label
)


class NotesPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.resources = []
        self.notes = []
        self.selected_resource = None
        self.create_widgets()
        self.load_resources()

    def create_widgets(self):
        toolbar_card = make_card(self)
        toolbar_card.pack(fill="x", pady=(0, 17))
        toolbar = tk.Frame(toolbar_card, bg=SURFACE, padx=15, pady=13)
        toolbar.pack(fill="x", padx=1, pady=1)

        make_label(
            toolbar, "منبع پژوهشی", size=9, color=MUTED, bg=SURFACE
        ).pack(side="right", padx=(0, 10))

        self.resource_combo = ttk.Combobox(
            toolbar, state="readonly", justify="right", width=42,
            font=(FONT, 9)
        )
        self.resource_combo.pack(side="right", padx=5)
        self.resource_combo.bind(
            "<<ComboboxSelected>>", self.on_resource_selected
        )

        self.add_button = make_button(
            toolbar, "+  یادداشت جدید", self.add_note, "primary"
        )
        self.add_button.pack(side="left", padx=(5, 0))

        heading = tk.Frame(self, bg=BG)
        heading.pack(fill="x", pady=(0, 10))
        make_label(
            heading, "یادداشت‌های پژوهشی", size=11,
            color=TEXT, bold=True, bg=BG
        ).pack(side="right")
        self.count_label = make_label(
            heading, "۰ یادداشت", size=8, color=MUTED, bg=BG
        )
        self.count_label.pack(side="left")

        table_card = make_card(self)
        table_card.pack(fill="both", expand=True)
        table_inner = tk.Frame(table_card, bg=SURFACE)
        table_inner.pack(fill="both", expand=True, padx=1, pady=1)

        columns = ("id", "content", "created", "updated")
        self.tree = ttk.Treeview(
            table_inner, columns=columns, show="headings", selectmode="browse"
        )
        headings = {
            "id": "شناسه",
            "content": "متن یادداشت",
            "created": "تاریخ ایجاد",
            "updated": "آخرین ویرایش"
        }
        widths = {"id": 65, "content": 460, "created": 165, "updated": 165}
        for column in columns:
            self.tree.heading(column, text=display_rtl(headings[column]), anchor="e")
            self.tree.column(
                column,
                width=widths[column],
                minwidth=65 if column == "id" else 110,
                anchor="e",
                stretch=column == "content"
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
        self.tree.bind("<Double-1>", lambda _event: self.edit_note())

        self.empty_label = make_label(
            table_inner,
            "یادداشتی برای این منبع وجود ندارد\nیک یادداشت تازه ثبت کنید.",
            size=10, color=MUTED, bg=SURFACE, justify="center"
        )
        self.empty_label.place(relx=0.5, rely=0.5, anchor="center")

        actions = tk.Frame(self, bg=BG)
        actions.pack(fill="x", pady=(13, 0))
        make_button(
            actions, "ویرایش یادداشت", self.edit_note, "secondary"
        ).pack(side="right", padx=(0, 7))
        make_button(
            actions, "حذف یادداشت", self.delete_note, "danger"
        ).pack(side="right", padx=4)
        make_label(
            actions, "برای ویرایش سریع، روی یادداشت دوبار کلیک کنید.",
            size=8, color="#6F8991", bg=BG
        ).pack(side="left", pady=10)

    def load_resources(self):
        try:
            self.resources = manager.get_resources()
        except Exception as error:
            messagebox.showerror(
                "خطا در دریافت منابع", str(error), parent=self
            )
            self.resources = []

        names = [display_rtl(f"{resource.resource_id}  |  {resource.title}") for resource in self.resources]
        self.resource_combo["values"] = names

        if self.resources:
            self.resource_combo.current(0)
            self.on_resource_selected()
            self.add_button.configure(state="normal")
        else:
            self.resource_combo.set("")
            self.selected_resource = None
            self.add_button.configure(state="disabled")
            self.refresh_notes()

    def on_resource_selected(self, _event=None):
        index = self.resource_combo.current()
        if index < 0 or index >= len(self.resources):
            self.selected_resource = None
        else:
            self.selected_resource = self.resources[index]
        self.refresh_notes()

    def refresh_notes(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        if self.selected_resource is None:
            self.notes = []
        else:
            try:
                self.notes = manager.get_notes(self.selected_resource.resource_id)
            except Exception as error:
                self.notes = []
                messagebox.showerror(
                    "خطا در دریافت یادداشت‌ها", str(error), parent=self
                )

        for index, note in enumerate(self.notes):
            content = " ".join(note.content.split())
            if len(content) > 115:
                content = content[:112] + "..."
            self.tree.insert(
                "", "end", iid=str(note.note_id),
                values=(note.note_id, display_rtl(content), note.created_at or "—", note.updated_at or "—"),
                tags=("even" if index % 2 else "odd",)
            )

        self.count_label.configure(text=display_rtl(f"{len(self.notes)} یادداشت"))
        if self.notes:
            self.empty_label.place_forget()
        else:
            self.empty_label.configure(
                text=display_rtl(
                    "ابتدا یک منبع علمی انتخاب کنید"
                    if self.selected_resource is None
                    else "یادداشتی برای این منبع وجود ندارد\nیک یادداشت تازه ثبت کنید."
                )
            )
            self.empty_label.place(relx=0.5, rely=0.5, anchor="center")

    def get_selected_note(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "انتخاب یادداشت", "ابتدا یک یادداشت را از جدول انتخاب کنید.",
                parent=self
            )
            return None
        note_id = int(selected[0])
        return next((note for note in self.notes if note.note_id == note_id), None)

    def open_note_form(self, note=None):
        if self.selected_resource is None:
            messagebox.showwarning(
                "انتخاب منبع", "ابتدا یک منبع علمی انتخاب کنید.", parent=self
            )
            return

        is_edit = note is not None
        window = tk.Toplevel(self)
        window.title(display_rtl("ویرایش یادداشت" if is_edit else "یادداشت جدید"))
        window.geometry("650x520")
        window.minsize(520, 420)
        window.configure(bg=BG)
        window.transient(self.winfo_toplevel())
        window.grab_set()

        header = tk.Frame(window, bg="#15343A", padx=23, pady=18)
        header.pack(fill="x")
        make_label(
            header, "یادداشت پژوهشی", size=14, color="#E9FFFF",
            bold=True, bg="#15343A"
        ).pack(anchor="e")
        make_label(
            header,
            f"منبع: {self.selected_resource.title}",
            size=8, color="#A9C7CA", bg="#15343A"
        ).pack(anchor="e", pady=(5, 0))

        editor_card = make_card(window)
        editor_card.pack(fill="both", expand=True, padx=22, pady=18)
        text_widget = RtlText(
            editor_card,
            font=(FONT, 10),
            bg=SURFACE_2,
            fg=TEXT,
            insertbackground=TEXT,
            selectbackground="#176E6B",
            wrap="word",
            relief="flat",
            padx=17,
            pady=15,
            undo=True,
            spacing1=3,
            spacing3=3
        )
        text_widget.pack(fill="both", expand=True, padx=1, pady=1)
        if is_edit:
            text_widget.set_value(note.content)
        text_widget.bind(
            "<KeyRelease>",
            lambda _event: text_widget.tag_add("rtl", "1.0", "end-1c")
        )

        buttons = tk.Frame(window, bg=BG)
        buttons.pack(fill="x", padx=22, pady=(0, 20))

        def save_note():
            content = text_widget.get_logical_text().strip()
            if not content:
                messagebox.showwarning(
                    "متن خالی", "متن یادداشت نمی‌تواند خالی باشد.", parent=window
                )
                text_widget.focus_set()
                return

            try:
                if is_edit:
                    result = manager.update_note(
                        note.note_id,
                        self.selected_resource.resource_id,
                        content
                    )
                else:
                    result = manager.add_note(
                        self.selected_resource.resource_id, content
                    )

                if result:
                    window.destroy()
                    self.refresh_notes()
                    messagebox.showinfo(
                        "ذخیره موفق", "یادداشت با موفقیت ذخیره شد.", parent=self
                    )
                else:
                    messagebox.showerror(
                        "ذخیره ناموفق", "تغییری در پایگاه داده ثبت نشد.", parent=window
                    )
            except Exception as error:
                messagebox.showerror(
                    "خطا در ذخیره یادداشت", f"ذخیره یادداشت انجام نشد:\n{error}",
                    parent=window
                )

        make_button(buttons, "انصراف", window.destroy, "quiet").pack(side="left")
        make_button(buttons, "ذخیره یادداشت", save_note, "primary").pack(side="left", padx=8)
        text_widget.focus_set()

    def add_note(self):
        self.open_note_form()

    def edit_note(self):
        note = self.get_selected_note()
        if note is not None:
            self.open_note_form(note)

    def delete_note(self):
        note = self.get_selected_note()
        if note is None:
            return

        confirm = messagebox.askyesno(
            "حذف یادداشت",
            "آیا از حذف این یادداشت مطمئن هستید؟",
            parent=self
        )
        if not confirm:
            return

        try:
            result = manager.delete_note(
                note.note_id, self.selected_resource.resource_id
            )
            if result:
                self.refresh_notes()
                messagebox.showinfo(
                    "انجام شد", "یادداشت با موفقیت حذف شد.", parent=self
                )
            else:
                messagebox.showerror(
                    "حذف ناموفق", "یادداشت موردنظر پیدا نشد.", parent=self
                )
        except Exception as error:
            messagebox.showerror(
                "خطا در حذف یادداشت", str(error), parent=self
            )
