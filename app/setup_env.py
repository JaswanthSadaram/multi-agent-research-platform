"""Run once: python setup_env.py

Asks for your login password and adds the missing settings to app/.env.
Existing settings are never changed. To reset one, delete its line and run this again.
"""
import secrets
from getpass import getpass
from pathlib import Path

from dotenv import dotenv_values

from auth import hash_password

ENV_FILE = Path(__file__).with_name(".env")


def main():
    existing = dotenv_values(ENV_FILE)
    new = {}

    if not existing.get("APP_PASSWORD_HASH"):
        password = getpass("Choose a login password (12+ characters, hidden while typing): ")
        if len(password) < 12:
            raise SystemExit("Too short. Nothing was changed.")
        if getpass("Type it again: ") != password:
            raise SystemExit("Passwords do not match. Nothing was changed.")
        new["APP_PASSWORD_HASH"] = hash_password(password)

    if not existing.get("SESSION_SECRET"):
        new["SESSION_SECRET"] = secrets.token_hex(32)

    if not existing.get("DATABASE_URL"):
        db_password = existing.get("POSTGRES_PASSWORD") or secrets.token_hex(24)
        if not existing.get("POSTGRES_PASSWORD"):
            new["POSTGRES_PASSWORD"] = db_password
        new["DATABASE_URL"] = f"postgresql://research:{db_password}@127.0.0.1:5432/research"

    if new:
        with ENV_FILE.open("a", encoding="utf-8") as f:
            f.write("\n" + "".join(f"{key}={value}\n" for key, value in new.items()))
    print("Added:", ", ".join(new) or "nothing, everything was already set")


if __name__ == "__main__":
    main()
