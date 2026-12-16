import sqlite3
import tempfile
import unittest
from datetime import date, timedelta
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from text_menu import TextBasedTaxiSystem


class TestBookingValidation(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db_path = str(Path(directory.name) / "test.db")

        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE bookings (
                    booking_id INTEGER PRIMARY KEY,
                    customer_id INTEGER,
                    pickup_location TEXT,
                    dropoff_location TEXT,
                    pickup_time TEXT,
                    booking_date TEXT,
                    vehicle_type TEXT,
                    status TEXT
                )
            """)
            conn.commit()

    def book(self, pickup="Kathmandu", dropoff="Bhaktapur",
             days=1, time="12:00", vehicle="Sedan"):

        app = TextBasedTaxiSystem()
        app.current_user = 1
        app.user_type = "customer"

        booking_date = (
            date.today() + timedelta(days=days)
        ).isoformat()

        with patch("text_menu.DB_PATH", self.db_path), \
             patch("builtins.input", side_effect=[
                 pickup, dropoff, booking_date, time, vehicle
             ]), patch("builtins.print"):
            app.book_taxi()

        with closing(sqlite3.connect(self.db_path)) as conn:
            return conn.execute(
                "SELECT vehicle_type, status FROM bookings"
            ).fetchall()

    def test_valid_booking(self):
        self.assertEqual(
            self.book(vehicle="suv"), [("SUV", "pending")]
        )

    def test_past_booking(self):
        self.assertEqual(self.book(days=-1), [])

    def test_booking_limit(self):
        self.assertEqual(self.book(days=91), [])

    def test_same_location(self):
        self.assertEqual(self.book(dropoff="kathmandu"), [])

    def test_invalid_location(self):
        self.assertEqual(self.book(pickup="AB"), [])

    def test_unknown_vehicle(self):
        self.assertEqual(self.book(vehicle="Truck"), [])

    def test_invalid_time(self):
        self.assertEqual(self.book(time="25:00"), [])


if __name__ == "__main__":
    unittest.main()
