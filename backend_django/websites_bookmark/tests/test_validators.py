from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from websites_bookmark.validators import (
    validate_alternatives,
    validate_bookmark_url,
)


class BookmarkURLValidatorTests(SimpleTestCase):
    def test_accepts_module_path(self):
        validate_bookmark_url("/dashboard/", "module")

    def test_rejects_empty_url(self):
        with self.assertRaises(ValidationError):
            validate_bookmark_url("", "module")

    def test_rejects_external_url_as_module(self):
        with self.assertRaises(ValidationError):
            validate_bookmark_url("https://example.com", "module")

    def test_rejects_relative_path_as_module(self):
        with self.assertRaises(ValidationError):
            validate_bookmark_url("dashboard/", "module")

    def test_accepts_external_http_url(self):
        validate_bookmark_url("https://example.com/path", "external")

    def test_rejects_external_url_without_valid_domain(self):
        with self.assertRaises(ValidationError):
            validate_bookmark_url("https://not-a-domain", "external")

    def test_rejects_non_http_external_scheme(self):
        with self.assertRaises(ValidationError):
            validate_bookmark_url("ftp://example.com/file", "external")

    def test_validate_alternatives_normalizes_and_deduplicates(self):
        items = [
            {
                "title": " بديل أول ",
                "url": "https://alt1.example.com",
                "reason": "أسرع",
            },
            {
                "title": "مكرر",
                "url": "https://alt1.example.com",
                "reason": "تكرار",
            },
        ]
        result = validate_alternatives(items)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "بديل أول")

    def test_validate_alternatives_rejects_invalid_url(self):
        with self.assertRaises(ValidationError):
            validate_alternatives([{"title": "سيئ", "url": "/internal/"}])
