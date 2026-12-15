import sqlite3
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch

from text_menu import TextBasedTaxiSystem
from password_utils import hash_password


class TestAuthentication(unittest.TestCase):

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        self.db_path = str(
            Path(self.directory.name) / "test.db"
        )

        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE drivers (
                    driver_id INTEGER PRIMARY KEY,
                    name TEXT,
                    email TEXT,
                    password TEXT,
                    status TEXT
                )
            """)
            conn.commit()

    def attempt_login(self, status, password="Test123"):
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute(
                "INSERT INTO drivers VALUES (?, ?, ?, ?, ?)",
                (1, "Test Driver", "driver@example.com",
                 hash_password("Test123"), status)
            )
            conn.commit()

        app = TextBasedTaxiSystem()

        with patch("text_menu.DB_PATH", self.db_path), \
             patch("builtins.input", side_effect=[
                 "driver@example.com", password
             ]), \
             patch("builtins.print"), \
             patch.object(app, "driver_menu") as menu:

            app.driver_login()
            return app.current_user, menu.called

    def test_approved_driver_login(self):
        self.assertEqual(
            self.attempt_login("available"), (1, True)
        )

    def test_pending_driver_login(self):
        self.assertEqual(
            self.attempt_login("pending"), (None, False)
        )

    def test_rejected_driver_login(self):
        self.assertEqual(
            self.attempt_login("rejected"), (None, False)
        )

    def test_incorrect_password(self):
        self.assertEqual(
            self.attempt_login("available", "incorrect"),
            (None, False)
        )

    def test_database_connection_failure(self):
        app = TextBasedTaxiSystem()

        with patch("builtins.input", side_effect=[
                 "driver@example.com", "Test123"
             ]), \
             patch("builtins.print"), \
             patch("text_menu.sqlite3.connect",
                   side_effect=sqlite3.OperationalError):

            app.driver_login()
            self.assertIsNone(app.current_user)


if __name__ == "__main__":
    unittest.main()
