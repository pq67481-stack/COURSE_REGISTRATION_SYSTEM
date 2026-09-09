import unittest
from unittest.mock import MagicMock

from auth_utils import hash_password, is_bcrypt_hash, verify_password
import Database as database_module


class AuthUtilsTests(unittest.TestCase):
    def test_hash_uses_bcrypt_prefix(self):
        hashed = hash_password("secret123")
        self.assertTrue(hashed.startswith("$2b$"))
        self.assertTrue(is_bcrypt_hash(hashed))

    def test_verify_accepts_correct_password(self):
        hashed = hash_password("secret123")
        self.assertTrue(verify_password("secret123", hashed))
        self.assertFalse(verify_password("wrong", hashed))

    def test_is_bcrypt_hash_rejects_plaintext(self):
        self.assertFalse(is_bcrypt_hash("admin123"))
        self.assertFalse(is_bcrypt_hash(""))
        self.assertFalse(is_bcrypt_hash(None))


class LoginUpgradeTests(unittest.TestCase):
    def test_login_upgrades_plaintext_password(self):
        db = database_module.DatabaseManager.__new__(database_module.DatabaseManager)
        cursor = MagicMock()
        cursor.fetchone.return_value = {
            "user_id": "sv01",
            "full_name": "Test Student",
            "password": "plainpass",
            "role": "Student",
        }
        db.conn = MagicMock()
        db.conn.cursor.return_value = cursor

        user = db.login("sv01", "plainpass")
        self.assertIsNotNone(user)
        self.assertTrue(is_bcrypt_hash(user["password"]))
        cursor.execute.assert_any_call(
            "UPDATE Users SET password=%s WHERE user_id=%s",
            (user["password"], "sv01"),
        )
        db.conn.commit.assert_called()

    def test_login_rejects_wrong_plaintext(self):
        db = database_module.DatabaseManager.__new__(database_module.DatabaseManager)
        cursor = MagicMock()
        cursor.fetchone.return_value = {
            "user_id": "sv01",
            "password": "plainpass",
        }
        db.conn = MagicMock()
        db.conn.cursor.return_value = cursor

        self.assertIsNone(db.login("sv01", "nope"))

    def test_login_verifies_bcrypt_hash(self):
        hashed = hash_password("secret123")
        db = database_module.DatabaseManager.__new__(database_module.DatabaseManager)
        cursor = MagicMock()
        cursor.fetchone.return_value = {
            "user_id": "sv01",
            "password": hashed,
        }
        db.conn = MagicMock()
        db.conn.cursor.return_value = cursor

        self.assertIsNotNone(db.login("sv01", "secret123"))
        self.assertIsNone(db.login("sv01", "wrong"))


if __name__ == "__main__":
    unittest.main()
