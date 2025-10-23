"""
工具函数模块
"""

import json
from datetime import datetime
from typing import Any, Dict, List

from .constants import (FILE_EXTENSIONS, MILLISECONDS_TO_SECONDS,
                        MSG_TYPE_AUDIO, MSG_TYPE_FILE, MSG_TYPE_IMAGE,
                        MSG_TYPE_MEDIA, MSG_TYPE_POST)
from .models import Attachment


def format_timestamp(ts: int) -> str:
    """格式化时间戳为 yyyy-mm-dd hh:mm:ss 格式

    Args:
        ts: 秒级时间戳

    Returns:
        str: 格式化后的时间字符串
    """
    if not ts:
        return ""
    try:
        dt = datetime.fromtimestamp(ts)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError, OSError):
        return ""


def convert_milliseconds_to_seconds(ms_str: str) -> int:
    """将毫秒级时间戳字符串转换为秒级整数

    Args:
        ms_str: 毫秒级时间戳字符串

    Returns:
        int: 秒级时间戳
    """
    try:
        return int(int(ms_str) / MILLISECONDS_TO_SECONDS) if ms_str.isdigit() else 0
    except (ValueError, TypeError):
        return 0


def extract_attachments_from_content(msg_type: str, content: str) -> List[Attachment]:
    """从消息内容中提取附件信息

    Args:
        msg_type: 消息类型
        content: 消息内容(JSON字符串)

    Returns:
        List[Attachment]: 附件列表
    """
    attachments = []
    try:
        content_dict = json.loads(content) if content else {}

        # 处理图片消息
        if msg_type == MSG_TYPE_IMAGE and "image_key" in content_dict:
            attachments.append(
                Attachment(
                    file_key=content_dict["image_key"],
                    type=MSG_TYPE_IMAGE,
                    file_name=f"image_{content_dict['image_key']}.{FILE_EXTENSIONS[MSG_TYPE_IMAGE]}",
                    size=0,
                )
            )

        # 处理文件消息
        elif msg_type == MSG_TYPE_FILE and "file_key" in content_dict:
            attachments.append(
                Attachment(
                    file_key=content_dict["file_key"],
                    type=MSG_TYPE_FILE,
                    file_name=content_dict.get("file_name", ""),
                    size=content_dict.get("file_size", 0),
                )
            )

        # 处理富文本消息中的图片和文件
        elif msg_type == MSG_TYPE_POST:
            _extract_post_attachments(content_dict, attachments)

        # 处理语音消息
        elif msg_type == MSG_TYPE_AUDIO and "file_key" in content_dict:
            attachments.append(
                Attachment(
                    file_key=content_dict["file_key"],
                    type=MSG_TYPE_AUDIO,
                    file_name=f"audio_{content_dict['file_key']}.{FILE_EXTENSIONS[MSG_TYPE_AUDIO]}",
                    size=content_dict.get("duration", 0),
                )
            )

        # 处理视频消息
        elif msg_type == MSG_TYPE_MEDIA and "file_key" in content_dict:
            default_name = (
                f"video_{content_dict['file_key']}.{FILE_EXTENSIONS[MSG_TYPE_MEDIA]}"
            )
            attachments.append(
                Attachment(
                    file_key=content_dict["file_key"],
                    type=MSG_TYPE_MEDIA,
                    file_name=content_dict.get("file_name", default_name),
                    size=content_dict.get("file_size", 0),
                )
            )

    except Exception as e:
        print(f"ERROR: extracting attachments from content: {e}")

    return attachments


def _extract_post_attachments(
    content_dict: Dict[str, Any], attachments: List[Attachment]
) -> None:
    """从富文本消息中提取附件

    Args:
        content_dict: 消息内容字典
        attachments: 附件列表(会被修改)
    """
    if "zh_cn" not in content_dict:
        return

    content_data = content_dict["zh_cn"]
    if "content" not in content_data:
        return

    for item in content_data["content"]:
        for element in item:
            if element.get("tag") == "img" and "image_key" in element:
                attachments.append(
                    Attachment(
                        file_key=element["image_key"],
                        type=MSG_TYPE_IMAGE,
                        file_name=f"image_{element['image_key']}.{FILE_EXTENSIONS[MSG_TYPE_IMAGE]}",
                        size=0,
                    )
                )
            elif element.get("tag") == "file" and "file_key" in element:
                attachments.append(
                    Attachment(
                        file_key=element["file_key"],
                        type=MSG_TYPE_FILE,
                        file_name=element.get("file_name", ""),
                        size=element.get("file_size", 0),
                    )
                )
