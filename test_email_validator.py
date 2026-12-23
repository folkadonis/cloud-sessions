"""Unit tests for email_validator.validate_email."""

import unittest

from email_validator import validate_email


class ValidateEmailTests(unittest.TestCase):
    def test_valid_email(self) -> None:
        self.assertTrue(validate_email("alex.taylor+shop@example.com"))

    def test_missing_at_sign(self) -> None:
        self.assertFalse(validate_email("alex.example.com"))

    def test_missing_domain(self) -> None:
        self.assertFalse(validate_email("alex@"))

    def test_none(self) -> None:
        self.assertFalse(validate_email(None))


if __name__ == "__main__":
    unittest.main()
