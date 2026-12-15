import io
import sqlite3
import tempfile
import unittest
from pathlib import Path
from contextlib import closing, redirect_stdout
from unittest.mock import patch

import database_setup
from password_utils import parse_hash, verify_password
from text_menu import TextBasedTaxiSystem


class TestDatabaseSecurity(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db_path = str(Path(directory.name) / "test.db")
        self.initialize_database()

    def initialize_database(self):
        with patch("database_setup.DB_PATH", self.db_path), \
             redirect_stdout(io.StringIO()):
            database_setup.create_database()

    def test_seed_passwords_are_hashed(self):
        with closing(sqlite3.connect(self.db_path)) as conn:
            for table in ("customers", "drivers", "admin"):
                rows = conn.execute(
                    f"SELECT password FROM {table}"
                ).fetchall()

                self.assertTrue(rows)

                for (stored,) in rows:
                    self.assertIsNotNone(parse_hash(stored))

    def test_existing_password_migration(self):
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                conn.execute(
                    "UPDATE customers SET password = ? WHERE email = ?",
                    ("Legacy123", "customer@gmail.com")
                )

        self.initialize_database()

        with closing(sqlite3.connect(self.db_path)) as conn:
            stored = conn.execute(
                "SELECT password FROM customers WHERE email = ?",
                ("customer@gmail.com",)
            ).fetchone()[0]

        self.assertTrue(verify_password("Legacy123", stored))

        self.initialize_database()

        with closing(sqlite3.connect(self.db_path)) as conn:
            stored_again = conn.execute(
                "SELECT password FROM customers WHERE email = ?",
                ("customer@gmail.com",)
            ).fetchone()[0]

        self.assertEqual(stored, stored_again)

    def test_login_all_roles(self):
        accounts = [
            ("customer", "customer@gmail.com", "customer123"),
            ("driver", "ram@gmail.com", "ram123"),
            ("admin", "admin@gmail.com", "admin123")
        ]

        for role, email, password in accounts:
            with self.subTest(role=role):
                app = TextBasedTaxiSystem()

                with patch("text_menu.DB_PATH", self.db_path), \
                     patch("builtins.input",
                           side_effect=[email, password]), \
                     patch("builtins.print"), \
                     patch.object(app, f"{role}_menu") as menu:

                    getattr(app, f"{role}_login")()

                    self.assertEqual(app.user_type, role)
                    self.assertIsNotNone(app.current_user)
                    menu.assert_called_once()


if __name__ == "__main__":
    unittest.main()
