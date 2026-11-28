class Resource:
    # ثابت‌های کلاس (جلوگیری از تکرار)
    VALID_TYPES = ["book", "article", "thesis", "report"]
    VALID_STATUSES = ["unread", "reading", "completed", "paused"]

    def __init__(self, resource_id, title, source_type, study_status, author=None ,year_of_publication=None):
        title = title.strip()

        if not title:
            raise ValueError("عنوان منبع نمی‌تواند خالی باشد.")

        if source_type not in Resource.VALID_TYPES:
            raise ValueError("نوع منبع معتبر نیست.")

        if study_status not in Resource.VALID_STATUSES:
            raise ValueError("وضعیت مطالعه معتبر نیست.")

        if year_of_publication is not None:
            if not isinstance(year_of_publication, int) or not 1000 <= year_of_publication <= 2100:
                raise ValueError("سال انتشار باید عددی بین ۱۰۰۰ تا ۲۱۰۰ باشد.")

        if author is not None:
            author = author.strip()
            if not author:
                author = None

        self.resource_id = resource_id
        self.title = title
        self.author = author
        self.year_of_publication = year_of_publication
        self.source_type = source_type
        self.study_status = study_status

    def display_info(self):
        print("شناسه:", self.resource_id)
        print("عنوان:", self.title)
        print("نویسنده:", self.author if self.author is not None else "نامشخص")
        print("سال انتشار:", self.year_of_publication if self.year_of_publication is not None else "نامشخص")
        print("نوع منبع:", self.source_type)
        print("وضعیت مطالعه:", self.study_status)

    def update_status(self, new_status):
        new_status = new_status.strip().lower()
        if new_status not in self.VALID_STATUSES:
            return False
        self.study_status = new_status
        return True

    def update_title(self, new_title):
        """عنوان رو تغییر می‌ده. اگه خالی نبود True برمی‌گردونه."""
        new_title = new_title.strip()
        if not new_title:
            return False
        self.title = new_title
        return True
    
    def update_author(self, new_author):
        if new_author is not None:
            new_author = new_author.strip()
        self.author = (new_author if new_author else None)
        return True
    
    def update_year(self, new_year):
        if new_year is not None:
            if not isinstance(new_year, int) or not 1000 <= new_year <= 2100:
                return False
        self.year_of_publication = new_year
        return True
    
    def update_source_type(self, new_source_type):
        new_source_type = new_source_type.strip().lower()
        if new_source_type not in self.VALID_TYPES:
            return False
        self.source_type = new_source_type
        return True
    

class Note:
    """A short research note attached to a resource."""

    def __init__(
        self,
        note_id,
        resource_id,
        content,
        created_at=None,
        updated_at=None
    ):
        content = content.strip()
        if not content:
            raise ValueError("متن یادداشت نمی‌تواند خالی باشد.")

        self.note_id = note_id
        self.resource_id = resource_id
        self.content = content
        self.created_at = created_at
        self.updated_at = updated_at

    def update_content(self, new_content):
        new_content = new_content.strip()
        if not new_content:
            return False
        self.content = new_content
        return True
