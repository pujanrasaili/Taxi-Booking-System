import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock, patch

try:
    import tkinter
except ImportError:
    tkinter = None

if tkinter is not None:
    from manage_bookings import ManageBookingsPage


@unittest.skipIf(tkinter is None, "Tkinter unavailable")
class TestGuiAssignment(unittest.TestCase):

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
                    booking_date TEXT,
                    pickup_time TEXT,
                    status TEXT
                );

                INSERT INTO drivers VALUES (1, 'available');

                INSERT INTO bookings VALUES (
                    1, NULL, '2027-01-01', '12:00', 'pending'
                );
            """)
            conn.commit()

        self.page = ManageBookingsPage.__new__(ManageBookingsPage)
        self.page.tree = Mock()
        self.page.tree.selection.return_value = ("booking",)
        self.page.tree.item.return_value = (1,)

        self.page.driver_combobox = Mock()
        self.page.driver_combobox.get.return_value = (
            "ID:1 - Test Driver (Sedan)"
        )

        self.page.check_driver_overlap = Mock(
            return_value=(True, "")
        )
        self.page.load_bookings = Mock()

    def assign(self):
        with patch("manage_bookings.DB_PATH", self.db_path), \
             patch("manage_bookings.messagebox"):
            self.page.assign_driver()

        with closing(sqlite3.connect(self.db_path)) as conn:
            return conn.execute(
                "SELECT driver_id, status FROM bookings WHERE booking_id = 1"
            ).fetchone()

    def update_database(self, query):
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute(query)
            conn.commit()

    def test_successful_assignment(self):
        self.assertEqual(self.assign(), (1, "in_progress"))

    def test_pending_driver_rejected(self):
        self.update_database(
            "UPDATE drivers SET status = 'pending'"
        )
        self.assertEqual(self.assign(), (None, "pending"))

    def test_rejected_driver(self):
        self.update_database(
            "UPDATE drivers SET status = 'rejected'"
        )
        self.assertEqual(self.assign(), (None, "pending"))

    def test_missing_driver(self):
        self.update_database("DELETE FROM drivers")
        self.assertEqual(self.assign(), (None, "pending"))

    def test_cancelled_booking(self):
        self.update_database(
            "UPDATE bookings SET status = 'cancelled'"
        )
        self.assertEqual(self.assign(), (None, "cancelled"))

    def test_overlapping_booking(self):
        self.page.check_driver_overlap.return_value = (
            False, "Booking overlap"
        )
        self.assertEqual(self.assign(), (None, "pending"))

    def test_connection_failure(self):
        with patch("manage_bookings.sqlite3.connect",
                   side_effect=sqlite3.OperationalError), \
             patch("manage_bookings.messagebox") as messages:
            self.page.assign_driver()
            messages.showerror.assert_called_once()


if __name__ == "__main__":
    unittest.main()
