"""附件上传与下载控制器。"""

import logging
import uuid as uuid_lib
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Request, UploadFile
from fastapi.responses import FileResponse

from framework.core.controller import Controller
from upload.rules import ATTACHMENT_RULES
from upload.upload_model import UploadModel

logger = logging.getLogger(__name__)


class UploadController(Controller):
    """处理前台附件上传与下载。"""

    def __init__(self, request: Request):
        super().__init__(request)
        self.model = UploadModel()

    def _storage_dir(self) -> Path:
        raw_path = self.config.get_str(
            "SITE_UPLOAD_DIR",
            str(Path(__file__).resolve().parents[2] / "site" / "storage"),
        )
        storage_dir = Path(raw_path)
        if not storage_dir.is_absolute():
            storage_dir = Path(__file__).resolve().parents[2] / storage_dir
        return storage_dir.resolve()

    @staticmethod
    def _is_within(base_dir: Path, path: Path) -> bool:
        try:
            path.relative_to(base_dir)
            return True
        except ValueError:
            return False

    async def upload(self, form_code: str, files: list[UploadFile]):
        """校验并保存附件，返回原上传接口的附件字段。"""
        code = str(form_code or "").strip().upper()
        rule = ATTACHMENT_RULES.get(code)
        if not rule:
            return self.error(
                400,
                "This form does not accept attachments.",
                {"form_code": "Unsupported form."},
            )
        if not files:
            return self.error(
                400,
                "No file received.",
                {"files": "Please choose at least one file."},
            )

        max_count = min(rule["max_count"], self.config.get_int("SITE_UPLOAD_MAX_COUNT", 5))
        if len(files) > max_count:
            message = f"You can upload up to {max_count} files."
            return self.error(400, message, {"files": message})

        max_mb = min(rule["max_mb"], self.config.get_int("SITE_UPLOAD_MAX_MB", 10))
        max_bytes = max_mb * 1024 * 1024
        storage_dir = self._storage_dir()
        target_dir = (storage_dir / code).resolve()
        if not self._is_within(storage_dir, target_dir):
            return self.error(400, "Invalid storage path.")
        target_dir.mkdir(parents=True, exist_ok=True)

        saved: list[dict] = []
        for index, upload in enumerate(files, start=1):
            original_name = Path(upload.filename or "").name
            if not original_name or "." not in original_name:
                return self.error(400, "Invalid file name.", {"files": "Invalid file name."})

            file_ext = original_name.rsplit(".", 1)[1].lower()
            if file_ext not in rule["extensions"]:
                allowed = ", ".join(sorted(rule["extensions"]))
                message = f"Unsupported file type. Allowed: {allowed}."
                return self.error(400, message, {"files": message})

            content = await upload.read(max_bytes + 1)
            if not content:
                return self.error(400, "Empty file.", {"files": "Empty file."})
            if len(content) > max_bytes:
                message = f"Each file must be {max_mb} MB or smaller."
                return self.error(400, message, {"files": message})

            storage_key = (
                f"{code}/{datetime.now(timezone.utc).strftime('%Y%m%d')}/"
                f"{uuid_lib.uuid4().hex}.{file_ext}"
            )
            target = (storage_dir / storage_key).resolve()
            if not self._is_within(storage_dir, target):
                return self.error(400, "Invalid storage path.")

            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)

            row = await self.model.create_upload(
                {
                    "form_code": code,
                    "original_name": original_name,
                    "file_ext": file_ext,
                    "mime_type": upload.content_type or "application/octet-stream",
                    "file_size": len(content),
                    "file_index": index,
                    "storage_key": storage_key,
                }
            )
            if not row:
                return self.error(500, "Failed to save attachment.")

            saved.append(
                {
                    "id": row["id"],
                    "uuid": str(row["uuid"]),
                    "original_name": row["original_name"],
                    "file_ext": row["file_ext"],
                    "file_size": row["file_size"],
                    "mime_type": row["mime_type"],
                }
            )

        logger.info("Uploaded %s files for %s", len(saved), code)
        return self.success(saved, "success")

    async def download(self, file_uuid: str):
        """按 UUID 返回受控存储目录中的附件。"""
        try:
            parsed_uuid = uuid_lib.UUID(str(file_uuid).strip())
        except (ValueError, AttributeError, TypeError):
            return self.error(404, "File not found.")

        row = await self.model.get_by_uuid(parsed_uuid)
        if not row:
            return self.error(404, "File not found.")

        storage_key = str(row.get("storage_key") or "")
        if not storage_key or Path(storage_key).is_absolute() or ".." in storage_key:
            return self.error(400, "Invalid storage path.")

        storage_dir = self._storage_dir()
        path = (storage_dir / storage_key).resolve()
        if not self._is_within(storage_dir, path) or not path.is_file():
            return self.error(404, "File not found.")

        return FileResponse(
            path,
            media_type=row.get("mime_type") or "application/octet-stream",
            filename=row.get("original_name"),
        )
