import hashlib
import hmac
import secrets

ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 600_000


def hash_password(password):
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, ITERATIONS
    )
    return f"{ALGORITHM}${ITERATIONS}${salt.hex()}${digest.hex()}"


def parse_hash(stored):
    try:
        algorithm, rounds, salt_hex, digest_hex = stored.split("$")

        if algorithm != ALGORITHM or rounds != str(ITERATIONS):
            return None

        if len(salt_hex) != 32 or len(digest_hex) != 64:
            return None

        salt = bytes.fromhex(salt_hex)
        digest = bytes.fromhex(digest_hex)

        if len(salt) != 16 or len(digest) != 32:
            return None

        return salt, digest

    except (AttributeError, ValueError):
        return None


def verify_password(password, stored):
    parsed = parse_hash(stored)

    if parsed is None:
        return False

    salt, expected = parsed

    actual = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, ITERATIONS
    )

    return hmac.compare_digest(actual, expected)


def migrate_passwords(conn):
    count = 0

    for table, key in (
        ("customers", "customer_id"),
        ("drivers", "driver_id"),
        ("admin", "aid")
    ):
        rows = conn.execute(
            f"SELECT {key}, password FROM {table}"
        ).fetchall()

        for user_id, stored in rows:
            if parse_hash(stored) is not None:
                continue

            if stored.startswith(ALGORITHM + "$"):
                raise ValueError(
                    "Malformed password hash; migration aborted"
                )

            conn.execute(
                f"UPDATE {table} SET password = ? WHERE {key} = ?",
                (hash_password(stored), user_id)
            )

            count += 1

    return count
