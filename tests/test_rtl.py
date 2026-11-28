import unittest

from gui.rtl import display_rtl


class PersianDisplayTests(unittest.TestCase):
    def test_latin_text_is_unchanged(self):
        self.assertEqual(display_rtl("ResearchYar 1.0"), "ResearchYar 1.0")

    def test_persian_text_is_shaped(self):
        source = "پژوهش‌یار"
        rendered = display_rtl(source)
        self.assertNotEqual(rendered, source)
        self.assertTrue(any(0xFB50 <= ord(char) <= 0xFEFF for char in rendered))

    def test_latin_words_and_numbers_keep_their_order(self):
        rendered = display_rtl("نسخه ResearchYar 1.0.0 منتشر شد")
        self.assertIn("ResearchYar", rendered)
        self.assertIn("1.0.0", rendered)

    def test_english_technical_phrase_stays_readable(self):
        rendered = display_rtl("اجرای برنامه با Python 3.14")
        self.assertIn("Python 3.14", rendered)

    def test_multiple_lines_are_preserved(self):
        rendered = display_rtl("خط اول\nخط دوم")
        self.assertEqual(rendered.count("\n"), 1)

    def test_plain_english_url_is_unchanged(self):
        url = "https://github.com/example/PajoheshYar"
        self.assertEqual(display_rtl(url), url)


if __name__ == "__main__":
    unittest.main()
