import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from text_menu import TextBasedTaxiSystem


class TestDriverAssignment(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db_path = str(Path(directory.name) / "test.db")

        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.executescript("""
                CREATE TABLE drivers (
                    driver_id INTEGER PRIMARY KEY,
                    status TEXT
                );

                CREATE TABLE bookings (
                    booking_id INTEGER PRIMARY KEY,
                    driver_id INTEGER,
                    pickup_time TEXT,
                    booking_date TEXT,
                    status TEXT
                );

                INSERT INTO bookings
                VALUES (1, NULL, '12:00', '2027-01-01', 'pending');
            """)
            conn.commit()

    def attempt_assignment(self, status, role="admin"):
        if status is not None:
            with closing(sqlite3.connect(self.db_path)) as conn:
                conn.execute(
                    "INSERT INTO drivers VALUES (?, ?)",
                    (1, status)
                )
                conn.commit()

        app = TextBasedTaxiSystem()
        app.current_user = 1
        app.user_type = role

        with patch("text_menu.DB_PATH", self.db_path), \
             patch("builtins.input", side_effect=["1", "1"]), \
             patch("builtins.print"):
            app.assign_driver_to_booking()

        with closing(sqlite3.connect(self.db_path)) as conn:
            return conn.execute(
                "SELECT driver_id, status FROM bookings WHERE booking_id = 1"
            ).fetchone()

    def test_approved_driver(self):
        self.assertEqual(
            self.attempt_assignment("available"),
            (1, "in_progress")
        )

    def test_pending_driver(self):
        self.assertEqual(
            self.attempt_assignment("pending"),
            (None, "pending")
        )

    def test_rejected_driver(self):
        self.assertEqual(
            self.attempt_assignment("rejected"),
            (None, "pending")
        )

    def test_nonexistent_driver(self):
        self.assertEqual(
            self.attempt_assignment(None),
            (None, "pending")
        )

    def test_unauthorized_user(self):
        self.assertEqual(
            self.attempt_assignment("available", "customer"),
            (None, "pending")
        )

    def test_completed_booking(self):
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("UPDATE bookings SET status = 'completed'")
            conn.commit()

        self.assertEqual(
            self.attempt_assignment("available"),
            (None, "completed")
        )

    def test_cancelled_booking(self):
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("UPDATE bookings SET status = 'cancelled'")
            conn.commit()

        self.assertEqual(
            self.attempt_assignment("available"),
            (None, "cancelled")
        )

    def test_already_assigned_booking(self):
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("INSERT INTO drivers VALUES (2, 'busy')")
            conn.execute("UPDATE bookings SET driver_id = 2")
            conn.commit()

        self.assertEqual(
            self.attempt_assignment("available"),
            (2, "pending")
        )


if __name__ == "__main__":
    unittest.main()
