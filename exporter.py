
import csv
from tkinter import filedialog

import manager
from gui.rtl import display_rtl, messagebox


def export_resources_to_csv(parent=None):
    resources = manager.get_resources()

    if not resources:
        messagebox.showinfo(
            "خروجی اطلاعات",
            "هیچ منبعی برای خروجی گرفتن وجود ندارد.",
            parent=parent
        )
        return

    file_path = filedialog.asksaveasfilename(
        title=display_rtl("ذخیره فهرست منابع"),
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")],
        initialfile="research_resources.csv",
        parent=parent
    )

    if not file_path:
        return

    try:
        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "شناسه",
                "عنوان",
                "نویسنده",
                "سال انتشار",
                "نوع منبع",
                "وضعیت مطالعه"
            ])

            type_labels = {
                "book": "کتاب",
                "article": "مقاله",
                "thesis": "پایان‌نامه",
                "report": "گزارش"
            }

            status_labels = {
                "unread": "مطالعه‌نشده",
                "reading": "در حال مطالعه",
                "completed": "تکمیل‌شده",
                "paused": "متوقف‌شده"
            }

            for resource in resources:
                writer.writerow([
                    resource.resource_id,
                    resource.title,
                    resource.author or "",
                    resource.year_of_publication or "",
                    type_labels.get(resource.source_type, resource.source_type),
                    status_labels.get(resource.study_status, resource.study_status)
                ])

        messagebox.showinfo(
            "خروجی موفق",
            "فهرست منابع با موفقیت ذخیره شد.",
            parent=parent
        )

    except (OSError, csv.Error) as error:
        messagebox.showerror(
            "خطا",
            f"ذخیره فایل با مشکل مواجه شد:\n{error}",
            parent=parent
        )
