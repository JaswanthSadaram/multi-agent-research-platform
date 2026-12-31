import hashlib
import hmac
import os
import time

from fastapi import HTTPException, Request

MAX_ATTEMPTS = 5
BLOCK_SECONDS = 15 * 60

failed_logins: list[float] = []  # times of recent wrong passwords


def hash_password(password: str, salt: bytes | None = None) -> str:
    """Return "salt:hash". The password cannot be worked out from this."""
    salt = salt or os.urandom(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**15, r=8, p=1,
                            maxmem=64 * 1024 * 1024)
    return f"{salt.hex()}:{digest.hex()}"


def check_password(password: str) -> None:
    """Raise an error if the password is wrong or there were too many attempts."""
    now = time.time()
    failed_logins[:] = [t for t in failed_logins if now - t < BLOCK_SECONDS]
    if len(failed_logins) >= MAX_ATTEMPTS:
        raise HTTPException(429, "Too many attempts. Try again in 15 minutes.")

    # Count the attempt first, so parallel requests cannot get extra guesses.
    failed_logins.append(now)
    stored = os.environ["APP_PASSWORD_HASH"]
    salt = bytes.fromhex(stored.split(":")[0])
    if not hmac.compare_digest(hash_password(password, salt), stored):
        raise HTTPException(401, "Wrong password.")
    failed_logins.clear()


def require_login(request: Request) -> None:
    if not request.session.get("logged_in"):
        raise HTTPException(401, "Please log in.")
