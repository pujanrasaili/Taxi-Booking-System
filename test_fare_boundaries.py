import unittest
from datetime import datetime
from fare_calculator import FareCalculator


class TestFareBoundaries(unittest.TestCase):

    def test_peak_hour_boundaries(self):
        cases = [
            (7, 59, 170),
            (8, 0, 255),
            (9, 59, 255),
            (10, 0, 170),
            (16, 59, 170),
            (17, 0, 255),
            (19, 59, 255),
            (20, 0, 170)
        ]

        for hour, minute, expected in cases:
            with self.subTest(hour=hour, minute=minute):
                pickup = datetime(2026, 12, 15, hour, minute)
                self.assertEqual(
                    FareCalculator.calculate_fare(
                        10, "Sedan", pickup
                    ),
                    expected
                )

    def test_night_hour_boundaries(self):
        cases = [
            (22, 59, 170),
            (23, 0, 221),
            (0, 0, 221),
            (5, 59, 221),
            (6, 0, 170)
        ]

        for hour, minute, expected in cases:
            with self.subTest(hour=hour, minute=minute):
                pickup = datetime(2026, 12, 15, hour, minute)
                self.assertEqual(
                    FareCalculator.calculate_fare(
                        10, "Sedan", pickup
                    ),
                    expected
                )

    def test_valid_pickup_time_string(self):
        self.assertEqual(
            FareCalculator.calculate_fare(
                10, "Sedan", "2026-12-15 09:00:00"
            ),
            255
        )

    def test_zero_distance_consistency(self):
        pickup = datetime(2026, 12, 15, 9, 0)
        fare = FareCalculator.calculate_fare(
            0, "Sedan", pickup
        )
        breakdown = FareCalculator.get_fare_breakdown(
            0, "Sedan", pickup
        )
        self.assertEqual(fare, breakdown["total"])

    def test_negative_distance_consistency(self):
        pickup = datetime(2026, 12, 15, 9, 0)
        fare = FareCalculator.calculate_fare(
            -5, "Sedan", pickup
        )
        breakdown = FareCalculator.get_fare_breakdown(
            -5, "Sedan", pickup
        )
        self.assertEqual(fare, breakdown["total"])


if __name__ == "__main__":
    unittest.main()
