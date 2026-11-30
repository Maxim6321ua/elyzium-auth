import hashlib
import hmac
import secrets
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1


@dataclass
class Account:
    xuid: str
    name: str
    salt: str
    password_hash: str
    registered_at: int
    last_login: int | None
    last_ip: str


def hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, dklen=32)
    return salt.hex(), digest.hex()


def password_matches(password: str, salt_hex: str, hash_hex: str) -> bool:
    try:
        _, digest = hash_password(password, bytes.fromhex(salt_hex))
    except ValueError:
        return False
    return hmac.compare_digest(digest, hash_hex)


class Storage:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(path)
        self._db.row_factory = sqlite3.Row
        self._db.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                xuid TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                registered_at INTEGER NOT NULL,
                last_login INTEGER,
                last_ip TEXT NOT NULL DEFAULT ''
            )
            """
        )
        self._db.commit()

    def close(self) -> None:
        self._db.close()

    def get(self, xuid: str) -> Account | None:
        row = self._db.execute("SELECT * FROM accounts WHERE xuid = ?", (xuid,)).fetchone()
        return self._account(row) if row is not None else None

    def find_name(self, name: str) -> Account | None:
        row = self._db.execute("SELECT * FROM accounts WHERE name = ? COLLATE NOCASE", (name,)).fetchone()
        return self._account(row) if row is not None else None

    def register(self, xuid: str, name: str, password: str, ip: str) -> None:
        salt, digest = hash_password(password)
        now = int(time.time())
        self._db.execute(
            """
            INSERT INTO accounts(xuid, name, salt, password_hash, registered_at, last_login, last_ip)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (xuid, name, salt, digest, now, now, ip),
        )
        self._db.commit()

    def check(self, account: Account, password: str) -> bool:
        return password_matches(password, account.salt, account.password_hash)

    def touch(self, xuid: str, name: str, ip: str) -> None:
        self._db.execute(
            "UPDATE accounts SET name = ?, last_login = ?, last_ip = ? WHERE xuid = ?",
            (name, int(time.time()), ip, xuid),
        )
        self._db.commit()

    def set_password(self, xuid: str, password: str) -> None:
        salt, digest = hash_password(password)
        self._db.execute("UPDATE accounts SET salt = ?, password_hash = ? WHERE xuid = ?", (salt, digest, xuid))
        self._db.commit()

    def delete_name(self, name: str) -> bool:
        cursor = self._db.execute("DELETE FROM accounts WHERE name = ? COLLATE NOCASE", (name,))
        self._db.commit()
        return cursor.rowcount > 0

    @staticmethod
    def _account(row: sqlite3.Row) -> Account:
        return Account(
            xuid=row["xuid"],
            name=row["name"],
            salt=row["salt"],
            password_hash=row["password_hash"],
            registered_at=row["registered_at"],
            last_login=row["last_login"],
            last_ip=row["last_ip"] or "",
        )
