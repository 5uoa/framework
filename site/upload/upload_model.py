"""表单附件模型。"""

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from framework.core.model import Model


class UploadModel(Model):
    """封装 form_attachments 的创建与查询。"""

    def __init__(self):
        super().__init__("form_attachments")

    async def create_upload(self, data: dict[str, Any]) -> Optional[dict[str, Any]]:
        """创建上传记录并返回完整附件信息。"""
        created_id = await self.create(
            {
                **data,
                "upload_status": "uploaded",
                "uploaded_at": datetime.now(timezone.utc),
            }
        )
        if created_id is None:
            return None

        return await self.get_by_id(
            created_id,
            fields=(
                "id,uuid,form_code,original_name,file_ext,mime_type,"
                "file_size,file_index,storage_key,upload_status"
            ),
        )

    async def get_by_uuid(self, uuid_value: UUID) -> Optional[dict[str, Any]]:
        """按 UUID 查询未删除的附件。"""
        filter = [
            {
                "group_logic": "and",
                "condition_logic": "and",
                "conditions": [
                    {"field": "uuid", "operator": "eq", "value": uuid_value},
                    {"field": "is_deleted", "operator": "eq", "value": 0},
                ],
            }
        ]
        return await self.get_first(
            filter=filter,
            fields=(
                "id,uuid,original_name,file_ext,mime_type,file_size,"
                "storage_key,upload_status"
            ),
        )
