import sqlite3
import unittest
from contextlib import closing
from password_utils import hash_password, verify_password, migrate_passwords


class TestPasswordUtils(unittest.TestCase):

    def test_correct_password(self):
        stored = hash_password("Example123")
        self.assertNotEqual(stored, "Example123")
        self.assertTrue(verify_password("Example123", stored))

    def test_wrong_password(self):
        stored = hash_password("Example123")
        self.assertFalse(verify_password("Wrong123", stored))

    def test_unique_salts(self):
        self.assertNotEqual(
            hash_password("Example123"),
            hash_password("Example123")
        )

    def test_plaintext_rejected(self):
        self.assertFalse(
            verify_password("Example123", "Example123")
        )

    def test_malformed_hash(self):
        for value in (
            None, "", "pbkdf2_sha256$600000$bad$bad"
        ):
            with self.subTest(value=value):
                self.assertFalse(
                    verify_password("Example123", value)
                )

    def test_migration_all_roles(self):
        with closing(sqlite3.connect(":memory:")) as conn:
            with conn:
                for table, key in (
                    ("customers", "customer_id"),
                    ("drivers", "driver_id"),
                    ("admin", "aid")
                ):
                    conn.execute(
                        f"CREATE TABLE {table} "
                        f"({key} INTEGER PRIMARY KEY, "
                        "password TEXT NOT NULL)"
                    )

                    conn.execute(
                        f"INSERT INTO {table} VALUES (?, ?)",
                        (1, "Example123")
                    )

                self.assertEqual(migrate_passwords(conn), 3)

                for table in ("customers", "drivers", "admin"):
                    stored = conn.execute(
                        f"SELECT password FROM {table}"
                    ).fetchone()[0]

                    self.assertTrue(
                        verify_password("Example123", stored)
                    )

                self.assertEqual(migrate_passwords(conn), 0)


if __name__ == "__main__":
    unittest.main()
