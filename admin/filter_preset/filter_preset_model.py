"""用户筛选方案数据访问。

筛选方案按「用户 + 页面」隔离，组织管理和 Demo 等列表页共用这一张表。
"""

import json
from typing import Any, Dict, List, Optional

import asyncpg

from framework.core.model import Model


class FilterPresetModel(Model):
    """筛选方案的增删改查。"""

    def __init__(self):
        super().__init__("filter_preset")
        self._table_ready = False

    async def ensure_table(self) -> None:
        """按需建表，避免首次部署依赖额外的迁移命令。"""
        if self._table_ready:
            return

        table = self.table_name
        await self.db.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {table} (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                user_id BIGINT NOT NULL,
                page VARCHAR(64) NOT NULL,
                name VARCHAR(64) NOT NULL,
                groups_logic VARCHAR(8) NOT NULL DEFAULT 'and',
                filter_groups JSONB NOT NULL DEFAULT '[]'::jsonb,
                create_by BIGINT DEFAULT 0,
                update_by BIGINT DEFAULT 0,
                create_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                update_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                delete_time TIMESTAMP,
                delete_by BIGINT DEFAULT 0,
                is_deleted SMALLINT NOT NULL DEFAULT 0 CHECK (is_deleted IN (0, 1)),
                remark TEXT
            )
            """
        )
        await self.db.execute(
            f"""
            CREATE UNIQUE INDEX IF NOT EXISTS ux_{table}_owner_name
            ON {table} (user_id, page, name)
            WHERE is_deleted = 0
            """
        )
        await self.db.execute(
            f"""
            CREATE INDEX IF NOT EXISTS idx_{table}_owner_page
            ON {table} (user_id, page, is_deleted)
            """
        )
        self._table_ready = True

    @staticmethod
    def _decode_groups(value: Any) -> List[Dict[str, Any]]:
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
            except (TypeError, ValueError):
                return []
            return parsed if isinstance(parsed, list) else []
        return []

    async def list_presets(self, user_id: int, page: str) -> List[Dict[str, Any]]:
        await self.ensure_table()
        rows = await self.db.fetch_all(
            f"""
            SELECT id, name, groups_logic, filter_groups, create_time, update_time
            FROM {self.table_name}
            WHERE user_id = $1 AND page = $2 AND is_deleted = 0
            ORDER BY create_time ASC, id ASC
            """,
            [user_id, page],
        )
        return [
            {
                "id": row["id"],
                "name": row["name"],
                "groups_logic": row["groups_logic"],
                "filter_groups": self._decode_groups(row["filter_groups"]),
                "create_time": row["create_time"],
                "update_time": row["update_time"],
            }
            for row in rows
        ]

    async def create_preset(
        self,
        user_id: int,
        page: str,
        name: str,
        groups_logic: str,
        filter_groups: List[Dict[str, Any]],
    ) -> Optional[int]:
        await self.ensure_table()
        try:
            row = await self.db.fetch_one(
                f"""
                INSERT INTO {self.table_name}
                    (user_id, page, name, groups_logic, filter_groups,
                     create_by, update_by, is_deleted)
                VALUES ($1, $2, $3, $4, $5::jsonb, $1, $1, 0)
                RETURNING id
                """,
                [
                    user_id,
                    page,
                    name,
                    groups_logic,
                    json.dumps(filter_groups, ensure_ascii=False),
                ],
            )
            return int(row["id"]) if row else None
        except asyncpg.UniqueViolationError:
            return None

    async def update_preset(
        self,
        preset_id: int,
        user_id: int,
        page: str,
        name: str,
        groups_logic: str,
        filter_groups: List[Dict[str, Any]],
    ) -> Optional[int]:
        await self.ensure_table()
        try:
            row = await self.db.fetch_one(
                f"""
                UPDATE {self.table_name}
                SET name = $4,
                    groups_logic = $5,
                    filter_groups = $6::jsonb,
                    update_by = $2,
                    update_time = CURRENT_TIMESTAMP
                WHERE id = $1
                  AND user_id = $2
                  AND page = $3
                  AND is_deleted = 0
                RETURNING id
                """,
                [
                    preset_id,
                    user_id,
                    page,
                    name,
                    groups_logic,
                    json.dumps(filter_groups, ensure_ascii=False),
                ],
            )
            return int(row["id"]) if row else None
        except asyncpg.UniqueViolationError:
            return None

    async def delete_preset(
        self, preset_id: int, user_id: int, page: Optional[str] = None
    ) -> int:
        await self.ensure_table()
        params: List[Any] = [preset_id, user_id]
        page_clause = ""
        if page:
            params.append(page)
            page_clause = " AND page = $3"
        result = await self.db.execute(
            f"""
            UPDATE {self.table_name}
            SET is_deleted = 1,
                delete_time = CURRENT_TIMESTAMP,
                delete_by = $2,
                update_by = $2,
                update_time = CURRENT_TIMESTAMP
            WHERE id = $1
              AND user_id = $2
              AND is_deleted = 0
              {page_clause}
            """,
            params,
        )
        try:
            return int(str(result).split()[-1])
        except (TypeError, ValueError, IndexError):
            return 0
