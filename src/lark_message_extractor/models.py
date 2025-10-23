"""
数据模型模块
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class Sender:
    """发送者信息"""

    id: str = ""
    id_type: str = ""
    sender_type: str = ""


@dataclass
class Attachment:
    """附件信息"""

    file_key: str
    type: str
    file_name: str
    size: int = 0
    local_path: str = ""


@dataclass
class Message:
    """消息数据模型"""

    chat_id: str
    message_id: str
    ts: str
    ts_timestamp: int
    sender: Sender
    body: str = ""
    chat_name: str = ""
    user_name: str = ""
    mentions: List[Dict[str, Any]] = field(default_factory=list)
    reactions: List[Dict[str, Any]] = field(default_factory=list)
    attachments: List[Attachment] = field(default_factory=list)
    reply_to_id: str = ""
    root_id: str = ""
    session_id: str = ""
    space_id: str = ""
    thread_id: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式

        Returns:
            Dict[str, Any]: 字典格式的消息数据
        """
        return {
            "chat_id": self.chat_id,
            "space_id": self.space_id,
            "thread_id": self.thread_id,
            "message_id": self.message_id,
            "ts": self.ts,
            "ts_timestamp": self.ts_timestamp,
            "sender": {
                "id": self.sender.id,
                "id_type": self.sender.id_type,
                "sender_type": self.sender.sender_type,
            },
            "body": self.body,
            "chat_name": self.chat_name,
            "user_name": self.user_name,
            "mentions": self.mentions,
            "reactions": self.reactions,
            "attachments": [
                {
                    "file_key": att.file_key,
                    "type": att.type,
                    "file_name": att.file_name,
                    "size": att.size,
                    "local_path": att.local_path,
                }
                for att in self.attachments
            ],
            "reply_to_id": self.reply_to_id,
            "root_id": self.root_id,
            "Session_id": self.session_id,
        }
