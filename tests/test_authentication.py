import unittest

from src.authentication import _normalize_allowed_emails


class NormalizeAllowedEmailsTests(unittest.TestCase):
    def test_normalizes_multiple_emails(self):
        emails = _normalize_allowed_emails(
            ["  Owner@example.com ", "friend@example.com"]
        )

        self.assertEqual(emails, {"owner@example.com", "friend@example.com"})

    def test_accepts_legacy_single_email_value(self):
        self.assertEqual(
            _normalize_allowed_emails("Owner@example.com"),
            {"owner@example.com"},
        )

    def test_rejects_empty_or_invalid_allowlists(self):
        self.assertIsNone(_normalize_allowed_emails([]))
        self.assertIsNone(_normalize_allowed_emails(["owner@example.com", " "]))
        self.assertIsNone(_normalize_allowed_emails(None))


if __name__ == "__main__":
    unittest.main()
