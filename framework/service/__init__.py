"""Service 服务模块

提供框架使用的七牛云存储与 WebSocket 连接管理封装。
"""

from .qiniu_service import QiniuService, qiniu_service
from .websocket_service import WebSocketService, websocket_service

__all__ = [
    "QiniuService",
    "qiniu_service",
    "WebSocketService",
    "websocket_service",
]
