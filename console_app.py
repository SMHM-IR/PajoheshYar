try:
    import fa_console  # type: ignore
except ImportError:
    pass  # اگه نصب نبود، برنامه کرش نکنه

from models import Resource
import database
import manager


# ================== توابع کمکی ==================

def check_id():
    while True:
        try:
            resource_id = int(input("شناسه منبع را وارد کنید: "))
            if resource_id <= 0:
                print("شناسه باید عددی مثبت باشد.")
                continue
            return resource_id
        except ValueError:
            print("لطفاً عدد وارد کنید.")


def ask_non_empty(prompt, error_msg):
    """از کاربر یه ورودی غیرخالی می‌گیره."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print(error_msg)


def ask_choice(prompt, valid_options, error_msg):
    """از کاربر یه ورودی معتبر از بین گزینه‌ها می‌گیره."""
    while True:
        value = input(prompt).lower().strip()
        if value in valid_options:
            return value
        print(error_msg)
        

def ask_optional_non_empty(prompt):
    value = input(prompt).strip()
    return value if value else None


def ask_optional_year(prompt):
    while True:
        value = input(prompt).strip()

        if not value:
            return None

        try:
            year = int(value)

            if 1000 <= year <= 2100:
                return year

            print("سال انتشار باید بین ۱۰۰۰ و ۲۱۰۰ باشد.")

        except ValueError:
            print("لطفاً فقط عدد وارد کنید.")


# ================== عملیات اصلی ==================

def create_resource():
    print("-------- افزودن منبع جدید --------")

    title = ask_non_empty(
        "عنوان منبع را وارد کنید: ",
        "عنوان منبع نمی‌تواند خالی باشد."
    )

    author = ask_optional_non_empty("نام نویسنده را وارد کنید: ")

    year = ask_optional_year("سال انتشار را وارد کنید: ")

    source_type = ask_choice(
        "نوع منبع را وارد کنید (book/article/thesis/report): ",
        Resource.VALID_TYPES,
        "نوع منبع معتبر نیست."
    )

    study_status = ask_choice(
        "وضعیت مطالعه را مشخص کنید (unread/reading/completed/paused): ",
        Resource.VALID_STATUSES,
        "وضعیت واردشده معتبر نیست."
    )

    resource_id = manager.add_resource(
    title,
    author,
    year,
    source_type,
    study_status
    )

    print(f"منبع با موفقیت ثبت شد. شناسه منبع: {resource_id}")


def show_resources():
    resources = manager.get_resources()

    if not resources:
        print("هیچ منبعی ثبت نشده است.")
        return

    for resource in resources:
        print("------------------------")
        resource.display_info()


def search_resource():
    resources = manager.get_resources()

    if not resources:
        print("هیچ منبعی برای جستجو وجود ندارد.")
        return

    keyword = ask_non_empty(
        "عنوان مورد نظر را وارد کنید: ",
        "عنوان منبع نمی‌تواند خالی باشد."
    )

    # نرمال‌سازی: حذف فاصله‌های اضافی + lowercase
    keyword = " ".join(keyword.split()).lower()

    found = False
    for resource in resources:
        title = " ".join(resource.title.split()).lower()
        if keyword in title:
            resource.display_info()
            print("------------------------")
            found = True

    if not found:
        print("هیچ منبعی پیدا نشد.")



def edit_resource():
    resources = manager.get_resources()

    if not resources:
        print("هیچ منبعی برای ویرایش وجود ندارد.")
        return

    resource_id = check_id()

    resource = None

    for item in resources:
        if item.resource_id == resource_id:
            resource = item
            break

    if resource is None:
        print("منبعی با این شناسه پیدا نشد.")
        return

    while True:
        print("\n--- ویرایش منبع ---")
        print("1. ویرایش عنوان")
        print("2. ویرایش نویسنده")
        print("3. ویرایش سال انتشار")
        print("4. ویرایش نوع منبع")
        print("5. ویرایش وضعیت مطالعه")
        print("0. بازگشت")

        choice = input("انتخاب کنید: ").strip()

        if choice == "1":
            new_title = ask_non_empty(
                "عنوان جدید: ",
                "عنوان نمی‌تواند خالی باشد."
            )
            resource.update_title(new_title)

        elif choice == "2":
            new_author = ask_optional_non_empty(
                "نام نویسنده جدید (برای حذف، خالی بگذارید): "
            )
            resource.update_author(new_author)

        elif choice == "3":
            new_year = ask_optional_year(
                "سال انتشار جدید (برای حذف، خالی بگذارید): "
            )
            resource.update_year(new_year)

        elif choice == "4":
            new_type = ask_choice(
                "نوع منبع (book/article/thesis/report): ",
                Resource.VALID_TYPES,
                "نوع منبع معتبر نیست."
            )
            resource.update_source_type(new_type)

        elif choice == "5":
            new_status = ask_choice(
                "وضعیت مطالعه (unread/reading/completed/paused): ",
                Resource.VALID_STATUSES,
                "وضعیت مطالعه معتبر نیست."
            )
            resource.update_status(new_status)

        elif choice == "0":
            return

        else:
            print("گزینه نامعتبر است.")
            continue

        result = manager.update_resource(resource)

        if result:
            print("\nاطلاعات منبع با موفقیت به‌روزرسانی شد.")
            resource.display_info()
        else:
            print("\nخطا در ذخیره تغییرات در پایگاه داده.")



def delete_resource():
    resources = manager.get_resources()
    
    if not resources:
        print("هیچ منبعی برای حذف وجود ندارد.")
        return

    resource_id = check_id()

    for resource in resources:
        if resource.resource_id == resource_id:

            result = manager.delete_resource(resource_id)

            if result:
                print("منبع با موفقیت حذف شد.")
            else:
                print("خطا: حذف منبع در پایگاه داده انجام نشد.")

            return

    print("منبعی با این شناسه پیدا نشد.")


def change_resource_status():
    resources = manager.get_resources()
    
    if not resources:
        print("هیچ منبعی برای تغییر وضعیت وجود ندارد.")
        return

    resource_id = check_id()

    for resource in resources:
        if resource.resource_id == resource_id:

            print(f"وضعیت فعلی: {resource.study_status}")

            new_status = ask_choice(
                "وضعیت جدید را وارد کنید: ",
                Resource.VALID_STATUSES,
                "وضعیت واردشده معتبر نیست."
            )

            if resource.change_status(new_status):
                result = manager.update_resource(resource)

                if result:
                    print("وضعیت مطالعه با موفقیت ویرایش شد.")
                    resource.display_info()
                else:
                    print("خطا: تغییر وضعیت در پایگاه داده انجام نشد.")
            else:
                print("وضعیت واردشده معتبر نیست.")

            return

    print("منبعی با این شناسه پیدا نشد.")


def manage_notes():
    resources = manager.get_resources()

    if not resources:
        print("هیچ منبعی برای مدیریت یادداشت‌ها وجود ندارد.")
        return

    resource_id = check_id()

    resource = next(
        (item for item in resources if item.resource_id == resource_id),
        None
    )

    if resource is None:
        print("منبعی با این شناسه پیدا نشد.")
        return

    while True:
        print(f"\n--- مدیریت یادداشت‌های: {resource.title} ---")
        print("1. ثبت یادداشت")
        print("2. نمایش یادداشت‌ها")
        print("3. ویرایش یادداشت")
        print("4. حذف یادداشت")
        print("0. بازگشت")

        choice = input("انتخاب کنید: ").strip()

        if choice == "1":
            content = ask_non_empty(
                "متن یادداشت را وارد کنید: ",
                "متن یادداشت نمی‌تواند خالی باشد."
            )

            note_id = manager.add_note(resource_id, content)
            print(f"یادداشت با موفقیت ثبت شد. شناسه: {note_id}")

        elif choice == "2":
            notes = manager.get_notes(resource_id)

            if not notes:
                print("این منبع هنوز یادداشتی ندارد.")
                continue

            for note in notes:
                print("\n--------------------")
                print("شناسه یادداشت:", note.note_id)
                print("متن:", note.content)
                print("تاریخ ایجاد:", note.created_at)
                print("آخرین ویرایش:", note.updated_at)

        elif choice == "3":
            notes = manager.get_notes(resource_id)

            if not notes:
                print("یادداشتی برای ویرایش وجود ندارد.")
                continue

            for note in notes:
                print(f"{note[0]}. {note[2]}")

            note_id = check_id()

            if not any(note[0] == note_id for note in notes):
                print("یادداشتی با این شناسه در این منبع وجود ندارد.")
                continue

            new_content = ask_non_empty(
                "متن جدید یادداشت: ",
                "متن یادداشت نمی‌تواند خالی باشد."
            )

            if manager.update_note(note_id, resource_id, new_content):
                print("یادداشت با موفقیت ویرایش شد.")
            else:
                print("ویرایش یادداشت انجام نشد.")

        elif choice == "4":
            notes = manager.get_notes(resource_id)

            if not notes:
                print("یادداشتی برای حذف وجود ندارد.")
                continue

            for note in notes:
                print(f"{note.note_id}. {note.content}")

            note_id = check_id()

            if not any(note.note_id == note_id for note in notes):
                print("یادداشتی با این شناسه در این منبع وجود ندارد.")
                continue

            if manager.delete_note(note_id, resource_id):
                print("یادداشت با موفقیت حذف شد.")
            else:
                print("حذف یادداشت انجام نشد.")

        elif choice == "0":
            return

        else:
            print("گزینه نامعتبر است.")


# ================== منو ==================

def show_menu():
    while True:
        print("""
        ==============================
                 پژوهش‌یار
        ==============================

        1. افزودن منبع جدید
        2. نمایش تمام منابع
        3. جست‌وجوی منبع
        4. ویرایش منبع
        5. حذف منبع
        6. تغییر وضعیت مطالعه
        7. مدیریت یادداشت‌های پژوهشی
        0. خروج از برنامه

        ==============================
        """)

        while True:
            try:
                user = int(input("انتخاب شما: "))
                break
            except ValueError:
                print("لطفاً فقط عدد وارد کنید.")

        if user == 1:
            create_resource()

        elif user == 2:
            show_resources()

        elif user == 3:
            search_resource()

        elif user == 4:
            edit_resource()

        elif user == 5:
            delete_resource()

        elif user == 6:
            change_resource_status()

        elif user == 7:
            manage_notes()

        elif user == 0:
            print("از پژوهش‌یار خارج شدید.")
            break
        else:
            print("گزینه نامعتبر است!")


# ================== main ==================

def main():
    database.initialize_database()

    show_menu()

if __name__ == "__main__":
    main()