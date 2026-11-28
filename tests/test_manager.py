import unittest

from models import Note, Resource


class ModelValidationTests(unittest.TestCase):
    def test_resource_rejects_empty_title(self):
        with self.assertRaises(ValueError):
            Resource(None, "   ", "book", "unread")

    def test_resource_allows_optional_author_and_year(self):
        resource = Resource(None, "عنوان معتبر", "book", "unread")
        self.assertIsNone(resource.author)
        self.assertIsNone(resource.year_of_publication)

    def test_note_rejects_blank_content_and_strips_text(self):
        with self.assertRaises(ValueError):
            Note(None, 1, "   ")
        note = Note(1, 2, "  متن یادداشت  ")
        self.assertEqual(note.content, "متن یادداشت")

    def test_note_update_rejects_blank_content(self):
        note = Note(1, 2, "متن قبلی")
        self.assertFalse(note.update_content("  "))
        self.assertEqual(note.content, "متن قبلی")


if __name__ == "__main__":
    unittest.main()
