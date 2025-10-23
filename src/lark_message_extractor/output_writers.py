"""
输出处理模块 - 负责将消息数据写入不同格式的文件
"""

import csv
import json
from pathlib import Path
from typing import Any, Dict, List

# CSV 字段定义
CSV_FIELDNAMES = [
    "chat_id",
    "chat_name",
    "message_id",
    "ts",
    "ts_timestamp",
    "sender_id",
    "sender_id_type",
    "sender_type",
    "user_name",
    "body",
    "mentions_count",
    "reactions_count",
    "attachments_count",
    "attachment_file_keys",
    "attachment_types",
    "attachment_file_names",
    "attachment_sizes",
    "attachment_local_paths",
    "reply_to_id",
    "root_id",
    "Session_id",
]

# 附件字段分隔符
ATTACHMENT_FIELD_SEPARATOR = "; "


class OutputWriter:
    """输出文件写入器基类"""

    def __init__(self, output_path: Path):
        """初始化输出写入器

        Args:
            output_path: 输出文件路径
        """
        self.output_path = output_path

    def write(self, messages: List[Dict[str, Any]]) -> None:
        """写入消息数据

        Args:
            messages: 消息列表
        """
        raise NotImplementedError("Subclasses must implement write()")


class JSONWriter(OutputWriter):
    """JSON 格式输出写入器"""

    def write(self, messages: List[Dict[str, Any]]) -> None:
        """写入 JSON 格式文件

        Args:
            messages: 消息列表
        """
        # 创建父目录
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

        # 写入 JSON 文件
        json_output = json.dumps(messages, ensure_ascii=False, indent=2)
        self.output_path.write_text(json_output, encoding="utf-8")


class CSVWriter(OutputWriter):
    """CSV 格式输出写入器"""

    @staticmethod
    def _flatten_message(msg: Dict[str, Any]) -> Dict[str, Any]:
        """将消息数据展平为 CSV 行

        Args:
            msg: 消息字典

        Returns:
            Dict[str, Any]: 展平后的数据行
        """
        sender = msg.get("sender", {})
        attachments = msg.get("attachments", [])

        # 使用列表推导式简化附件字段提取
        def join_attachment_field(field_name: str) -> str:
            return ATTACHMENT_FIELD_SEPARATOR.join(
                str(att.get(field_name, "")) for att in attachments
            )

        return {
            "chat_id": msg.get("chat_id", ""),
            "chat_name": msg.get("chat_name", ""),
            "message_id": msg.get("message_id", ""),
            "ts": msg.get("ts", ""),
            "ts_timestamp": msg.get("ts_timestamp", ""),
            "sender_id": sender.get("id", ""),
            "sender_id_type": sender.get("id_type", ""),
            "sender_type": sender.get("sender_type", ""),
            "user_name": msg.get("user_name", ""),
            "body": msg.get("body", ""),
            "mentions_count": len(msg.get("mentions", [])),
            "reactions_count": len(msg.get("reactions", [])),
            "attachments_count": len(attachments),
            "attachment_file_keys": join_attachment_field("file_key"),
            "attachment_types": join_attachment_field("type"),
            "attachment_file_names": join_attachment_field("file_name"),
            "attachment_sizes": join_attachment_field("size"),
            "attachment_local_paths": join_attachment_field("local_path"),
            "reply_to_id": msg.get("reply_to_id", ""),
            "root_id": msg.get("root_id", ""),
            "Session_id": msg.get("Session_id", ""),
        }

    def write(self, messages: List[Dict[str, Any]]) -> None:
        """写入 CSV 格式文件

        Args:
            messages: 消息列表
        """
        if not messages:
            return

        # 创建父目录
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

        # 写入 CSV 文件 (使用 UTF-8 BOM 确保 Excel 正确显示中文)
        with open(self.output_path, "w", newline="", encoding="utf-8-sig") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()

            for msg in messages:
                row = self._flatten_message(msg)
                writer.writerow(row)
