import sqlite3
import unittest
from datetime import date, timedelta
from unittest.mock import patch

from text_menu import TextBasedTaxiSystem


class TestBookingErrors(unittest.TestCase):

    def test_invalid_booking_date(self):
        app = TextBasedTaxiSystem()

        with patch("builtins.input", side_effect=[
            "Kathmandu", "Bhaktapur",
            "invalid", "12:00", "Sedan"
        ]), patch("builtins.print") as output:
            app.book_taxi()

        self.assertTrue(any(
            "Invalid date/time" in str(call)
            for call in output.call_args_list
        ))

    def test_booking_connection_failure(self):
        app = TextBasedTaxiSystem()

        with patch("builtins.input", side_effect=[
            "Kathmandu", "Bhaktapur",
            (date.today() + timedelta(days=1)).isoformat(), "12:00", "Sedan"
        ]), patch("builtins.print") as output, \
             patch("text_menu.sqlite3.connect",
                   side_effect=sqlite3.OperationalError):
            app.book_taxi()

        self.assertTrue(any(
            "Database error" in str(call)
            for call in output.call_args_list
        ))


if __name__ == "__main__":
    unittest.main()
