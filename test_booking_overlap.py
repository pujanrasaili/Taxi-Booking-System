import sqlite3
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch

try:
    import tkinter
except ImportError:
    tkinter = None

if tkinter is not None:
    from manage_bookings import ManageBookingsPage


@unittest.skipIf(tkinter is None, "Tkinter unavailable")
class TestBookingOverlap(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db_path = str(Path(directory.name) / "test.db")

        self.page = ManageBookingsPage.__new__(
            ManageBookingsPage
        )

        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.executescript("""
                CREATE TABLE bookings (
                    booking_id INTEGER PRIMARY KEY,
                    driver_id INTEGER,
                    pickup_location TEXT,
                    dropoff_location TEXT,
                    booking_date TEXT,
                    pickup_time TEXT,
                    status TEXT
                );

                INSERT INTO bookings VALUES (
                    1, 1, 'Kathmandu', 'Bhaktapur',
                    '2027-01-01', '12:00', 'in_progress'
                );
            """)
            conn.commit()

    def check(self, driver=1, booking_date="2027-01-01",
              booking_id=None):
        with patch("manage_bookings.DB_PATH", self.db_path):
            return self.page.check_driver_overlap(
                driver, booking_date, "12:00", booking_id
            )

    def test_existing_conflict(self):
        self.assertFalse(self.check()[0])

    def test_different_driver(self):
        self.assertTrue(self.check(driver=2)[0])

    def test_different_date(self):
        self.assertTrue(
            self.check(booking_date="2027-01-02")[0]
        )

    def test_ignore_current_booking(self):
        self.assertTrue(self.check(booking_id=1)[0])

    def test_inactive_bookings(self):
        for status in ["cancelled", "completed"]:
            with self.subTest(status=status):
                with closing(sqlite3.connect(self.db_path)) as conn:
                    conn.execute(
                        "UPDATE bookings SET status = ?",
                        (status,)
                    )
                    conn.commit()

                self.assertTrue(self.check()[0])

    def test_connection_failure(self):
        with patch("manage_bookings.sqlite3.connect",
                   side_effect=sqlite3.OperationalError):
            result = self.page.check_driver_overlap(
                1, "2027-01-01", "12:00"
            )
            self.assertFalse(result[0])

    def test_reuse_transaction_connection(self):
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")

            result = self.page.check_driver_overlap(
                1, "2027-01-01", "12:00", conn=conn
            )

            self.assertFalse(result[0])

            # The caller's connection must remain open.
            self.assertEqual(
                conn.execute("SELECT 1").fetchone()[0], 1
            )


if __name__ == "__main__":
    unittest.main()
