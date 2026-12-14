import unittest
from datetime import datetime
from fare_calculator import FareCalculator


class TestFareCalculator(unittest.TestCase):

    def test_standard_fare(self):
        self.assertEqual(
            FareCalculator.calculate_fare(10, "Sedan"), 170
        )

    def test_vehicle_types(self):
        expected_fares = {
            "Sedan": 170,
            "SUV": 260,
            "Hatchback": 140,
            "Van": 300,
            "Bike": 110
        }

        for vehicle, expected in expected_fares.items():
            with self.subTest(vehicle=vehicle):
                self.assertEqual(
                    FareCalculator.calculate_fare(10, vehicle),
                    expected
                )

    def test_peak_hour_fare(self):
        pickup = datetime(2026, 12, 14, 9, 0)
        self.assertEqual(
            FareCalculator.calculate_fare(10, "Sedan", pickup),
            255
        )

    def test_night_fare(self):
        pickup = datetime(2026, 12, 14, 23, 30)
        self.assertEqual(
            FareCalculator.calculate_fare(10, "Sedan", pickup),
            221
        )

    def test_zero_distance(self):
        self.assertEqual(
            FareCalculator.calculate_fare(0, "Sedan"), 50
        )

    def test_negative_distance(self):
        self.assertEqual(
            FareCalculator.calculate_fare(-5, "Sedan"), 50
        )

    def test_invalid_pickup_time(self):
        self.assertEqual(
            FareCalculator.calculate_fare(10, "Sedan", "invalid"),
            170
        )

    def test_unknown_vehicle(self):
        self.assertEqual(
            FareCalculator.calculate_fare(10, "Unknown"), 170
        )

    def test_fractional_distance(self):
        self.assertEqual(
            FareCalculator.calculate_fare(2.75, "Sedan"), 83
        )

    def test_fare_breakdown(self):
        result = FareCalculator.get_fare_breakdown(10, "Sedan")
        self.assertEqual(result["base_fare"], 50)
        self.assertEqual(result["distance_fare"], 120)
        self.assertEqual(result["subtotal"], 170)
        self.assertEqual(result["multiplier"], 1.0)
        self.assertEqual(result["total"], 170)


if __name__ == "__main__":
    unittest.main()
