"""列表页保存筛选条件的控制器。"""

import re
from typing import Any, Dict, List, Optional, Tuple

from fastapi import Request

from framework.core.auth import get_current_user
from framework.core.controller import Controller

from .filter_preset_model import FilterPresetModel


PAGE_PATTERN = re.compile(r"^[a-z][a-z0-9_-]{0,63}$")


class FilterPresetController(Controller):
    """按登录用户保存、读取和管理筛选方案。"""

    def __init__(self, request: Request):
        super().__init__(request)
        self.model = FilterPresetModel()

    @staticmethod
    def _clean_page(value: Any) -> Optional[str]:
        page = str(value or "").strip()
        return page if PAGE_PATTERN.fullmatch(page) else None

    @staticmethod
    def _clean_name(value: Any) -> Optional[str]:
        name = str(value or "").strip()
        return name if name and len(name) <= 64 else None

    @staticmethod
    def _clean_groups_logic(value: Any) -> str:
        return "or" if str(value or "").lower() == "or" else "and"

    @staticmethod
    def _clean_filter_groups(value: Any) -> Optional[List[Dict[str, Any]]]:
        if not isinstance(value, list) or len(value) > 50:
            return None

        cleaned: List[Dict[str, Any]] = []
        for group in value:
            if not isinstance(group, dict):
                return None
            conditions = group.get("conditions", [])
            if not isinstance(conditions, list) or len(conditions) > 200:
                return None
            if any(not isinstance(condition, dict) for condition in conditions):
                return None
            cleaned.append(
                {
                    "groupLogic": "or"
                    if str(
                        group.get("groupLogic")
                        or group.get("group_logic")
                        or ""
                    ).lower()
                    == "or"
                    else "and",
                    "conditionLogic": "or"
                    if str(
                        group.get("conditionLogic")
                        or group.get("condition_logic")
                        or ""
                    ).lower()
                    == "or"
                    else "and",
                    "conditions": conditions,
                }
            )
        return cleaned

    async def _payload(self) -> Dict[str, Any]:
        try:
            data = await self.request.json()
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    async def _context(self) -> Tuple[int, Dict[str, Any]]:
        current_user = await get_current_user(self.request)
        return int(current_user["id"]), current_user

    async def _validated_payload(
        self, data: Dict[str, Any]
    ) -> Tuple[Optional[str], Optional[str], str, Optional[List[Dict[str, Any]]]]:
        return (
            self._clean_page(data.get("page")),
            self._clean_name(data.get("name")),
            self._clean_groups_logic(data.get("groups_logic") or data.get("groupsLogic")),
            self._clean_filter_groups(
                data.get("filter_groups") or data.get("filterGroups")
            ),
        )

    async def list_presets(self):
        try:
            user_id, _ = await self._context()
            data = await self._payload()
            page = self._clean_page(data.get("page"))
            if not page:
                return self.error(message="page 参数不合法")
            items = await self.model.list_presets(user_id, page)
            return self.success({"items": items})
        except Exception as exc:
            return self.error(message=f"获取筛选方案失败: {exc}")

    async def save_preset(self):
        try:
            user_id, _ = await self._context()
            page, name, groups_logic, filter_groups = await self._validated_payload(
                await self._payload()
            )
            if not page:
                return self.error(message="page 参数不合法")
            if not name:
                return self.error(message="方案名称不能为空且不能超过 64 个字符")
            if filter_groups is None:
                return self.error(message="筛选条件格式不正确")
            preset_id = await self.model.create_preset(
                user_id, page, name, groups_logic, filter_groups
            )
            if preset_id is None:
                return self.error(code=409, message="该页面已存在同名筛选方案")
            return self.success({"id": preset_id}, message="保存成功")
        except Exception as exc:
            return self.error(message=f"保存筛选方案失败: {exc}")

    async def update_preset(self):
        try:
            user_id, _ = await self._context()
            data = await self._payload()
            try:
                preset_id = int(data.get("id"))
            except (TypeError, ValueError):
                return self.error(message="方案 ID 不合法")
            page, name, groups_logic, filter_groups = await self._validated_payload(data)
            if not page:
                return self.error(message="page 参数不合法")
            if not name:
                return self.error(message="方案名称不能为空且不能超过 64 个字符")
            if filter_groups is None:
                return self.error(message="筛选条件格式不正确")
            updated_id = await self.model.update_preset(
                preset_id, user_id, page, name, groups_logic, filter_groups
            )
            if updated_id is None:
                return self.error(code=409, message="筛选方案不存在或名称已被占用")
            return self.success({"id": updated_id}, message="更新成功")
        except Exception as exc:
            return self.error(message=f"更新筛选方案失败: {exc}")

    async def delete_preset(self):
        try:
            user_id, _ = await self._context()
            data = await self._payload()
            try:
                preset_id = int(data.get("id"))
            except (TypeError, ValueError):
                return self.error(message="方案 ID 不合法")
            page = self._clean_page(data.get("page")) if data.get("page") else None
            if data.get("page") and not page:
                return self.error(message="page 参数不合法")
            affected = await self.model.delete_preset(preset_id, user_id, page)
            if not affected:
                return self.error(code=404, message="筛选方案不存在")
            return self.success(message="删除成功")
        except Exception as exc:
            return self.error(message=f"删除筛选方案失败: {exc}")
