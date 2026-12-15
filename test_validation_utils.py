import unittest
from datetime import date, timedelta
from validation_utils import ValidationUtils as V


class TestValidationUtils(unittest.TestCase):

    def assertValid(self, result):
        self.assertEqual(result, (True, ""))

    def assertInvalid(self, result):
        self.assertFalse(result[0])
        self.assertTrue(result[1])

    def test_email(self):
        self.assertValid(V.validate_email("user@example.com"))
        for value in ["", "invalid", "user@@example.com"]:
            with self.subTest(value=value):
                self.assertInvalid(V.validate_email(value))

    def test_password(self):
        self.assertValid(V.validate_password("Taxi123"))
        for value in ["", "abc", "abcdef", "123456"]:
            with self.subTest(value=value):
                self.assertInvalid(V.validate_password(value))

    def test_phone(self):
        self.assertValid(V.validate_phone("9841234567"))
        self.assertValid(V.validate_phone("+9779841234567"))
        self.assertInvalid(V.validate_phone("12345"))
        self.assertInvalid(V.validate_phone("abcdefghij"))

    def test_name(self):
        self.assertValid(V.validate_name("Ram Sharma"))
        self.assertInvalid(V.validate_name("Ram123"))
        self.assertInvalid(V.validate_name(""))
        self.assertInvalid(V.validate_name("A"))

    def test_license_number(self):
        self.assertValid(V.validate_license_number("DL123456"))
        self.assertInvalid(V.validate_license_number("123"))
        self.assertInvalid(V.validate_license_number("DL@123"))

    def test_vehicle_number(self):
        self.assertValid(V.validate_vehicle_number("KA01AB1234"))
        self.assertValid(V.validate_vehicle_number("ka-01-ab-1234"))
        self.assertInvalid(V.validate_vehicle_number("INVALID"))

    def test_booking_date(self):
        today = date.today()

        for days in [0, 1, 90]:
            with self.subTest(days=days):
                value = (today + timedelta(days=days)).isoformat()
                self.assertValid(V.validate_booking_date(value))

        for days in [-1, 91]:
            with self.subTest(days=days):
                value = (today + timedelta(days=days)).isoformat()
                self.assertInvalid(V.validate_booking_date(value))

        self.assertInvalid(V.validate_booking_date("invalid"))

    def test_booking_time(self):
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        self.assertValid(V.validate_booking_time(tomorrow, "09:30"))
        self.assertInvalid(V.validate_booking_time(tomorrow, "25:00"))
        self.assertInvalid(V.validate_booking_time(tomorrow, "10:60"))
        self.assertInvalid(V.validate_booking_time(tomorrow, ""))

    def test_location(self):
        self.assertValid(V.validate_location("Kathmandu"))
        self.assertValid(V.validate_location("New Road, Kathmandu"))
        self.assertInvalid(V.validate_location("AB"))
        self.assertInvalid(V.validate_location("@@@"))

    def test_same_location(self):
        self.assertValid(V.validate_same_location(
            "Kathmandu", "Bhaktapur"
        ))
        self.assertInvalid(V.validate_same_location(
            "Kathmandu", " kathmandu "
        ))

    def test_address(self):
        self.assertValid(V.validate_address("Kathmandu, Nepal"))
        self.assertInvalid(V.validate_address(""))
        self.assertInvalid(V.validate_address("AB"))
        self.assertInvalid(V.validate_address("A" * 501))

    def test_fare_limits(self):
        for value in [10, 500, 10000]:
            with self.subTest(value=value):
                self.assertValid(V.validate_fare(value))

        for value in [-1, 0, 9, 10001, "invalid"]:
            with self.subTest(value=value):
                self.assertInvalid(V.validate_fare(value))

    def test_distance_limits(self):
        for value in [1, 20, 500]:
            with self.subTest(value=value):
                self.assertValid(V.validate_distance(value))

        for value in [-1, 0, 0.5, 501, "invalid"]:
            with self.subTest(value=value):
                self.assertInvalid(V.validate_distance(value))

    def test_reject_nan_fare(self):
        self.assertInvalid(V.validate_fare("nan"))

    def test_reject_nan_distance(self):
        self.assertInvalid(V.validate_distance("nan"))

    def test_reject_past_booking_time(self):
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        self.assertInvalid(V.validate_booking_time(yesterday, "12:00"))


if __name__ == "__main__":
    unittest.main()
