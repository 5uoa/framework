"""Create the first administrator from environment variables.

Required environment variables:
    ADMIN_USERNAME
    ADMIN_PASSWORD

Optional:
    ADMIN_NAME (defaults to ADMIN_USERNAME)

The password is never printed. Running the script again with the same username
does not overwrite the existing account.
"""

import asyncio
import os
import sys
from pathlib import Path

import asyncpg
import bcrypt

project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from framework import config  # noqa: E402


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise SystemExit(f"Missing required environment variable: {name}")
    return value


async def _create_admin() -> None:
    username = _required_env("ADMIN_USERNAME")
    password = _required_env("ADMIN_PASSWORD")
    name = os.environ.get("ADMIN_NAME", "").strip() or username

    if len(password) < 12:
        raise SystemExit("ADMIN_PASSWORD must contain at least 12 characters.")

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode(
        "utf-8"
    )
    connection = await asyncpg.connect(
        host=config.get_str("PG_HOST", "127.0.0.1"),
        port=config.get_int("PG_PORT", 5432),
        database=config.get_str("PG_DBNAME", "xf"),
        user=config.get_str("PG_USER", "postgres"),
        password=config.get_str("PG_PASSWORD", ""),
        ssl=False,
    )
    try:
        async with connection.transaction():
            role_id = await connection.fetchval(
                """
                SELECT id FROM x_role
                WHERE code = 'admin' AND is_deleted = 0
                ORDER BY id
                LIMIT 1
                """
            )
            if role_id is None:
                raise SystemExit("The admin role is missing. Run INIT.SQL first.")

            existing_id = await connection.fetchval(
                "SELECT id FROM x_user WHERE username = $1 LIMIT 1",
                username,
            )
            if existing_id is not None:
                raise SystemExit(f"User '{username}' already exists; no changes were made.")

            user_id = await connection.fetchval(
                """
                INSERT INTO x_user (title, username, password, name, status, is_deleted)
                VALUES ($1, $2, $3, $4, 1, 0)
                RETURNING id
                """,
                "管理员",
                username,
                password_hash,
                name,
            )
            await connection.execute(
                """
                INSERT INTO x_user_role
                    (user_id, role_id, title, status, is_deleted)
                VALUES ($1, $2, $3, 1, 0)
                """,
                user_id,
                role_id,
                "管理员",
            )
    finally:
        await connection.close()

    print(f"Administrator created: id={user_id}, username={username}")


if __name__ == "__main__":
    asyncio.run(_create_admin())
