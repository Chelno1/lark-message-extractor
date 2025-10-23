"""
消息导出器模块
"""

import sys
from pathlib import Path
from typing import Any, Dict, List

from .api_client import LarkAPIClient
from .config import Config
from .models import Message, Sender
from .utils import (
    convert_milliseconds_to_seconds,
    extract_attachments_from_content,
    format_timestamp,
)


class MessageExporter:
    """消息导出器类"""

    def __init__(self, config: Config):
        """初始化导出器

        Args:
            config: 配置对象
        """
        self.config = config
        self.client = LarkAPIClient(config.app_id, config.app_secret)
        self._chat_name_cache: Dict[str, str] = {}
        self._user_name_cache: Dict[str, str] = {}

    def ensure_bot_in_chat(self) -> None:
        """确保机器人在群组中,如果不在则尝试添加

        Raises:
            BotNotInChatError: 添加机器人失败时
        """
        print("Checking if bot is in chat...")
        is_in_chat = self.client.check_bot_in_chat(self.config.chat_id)

        if not is_in_chat:
            print("Bot is not in the chat, trying to add it...")
            self.client.add_bot_to_chat(self.config.chat_id)
            print("Bot successfully added to chat")

    def fetch_messages(self) -> List[Dict[str, Any]]:
        """获取聊天消息

        Returns:
            List[Dict[str, Any]]: 原始消息列表
        """
        print("Getting chat messages...\n")
        messages = self.client.get_chat_messages(
            self.config.chat_id,
            self.config.start_timestamp,
            self.config.end_timestamp,
        )
        print(f"Retrieved {len(messages)} messages\n")
        return messages

    def process_message(self, msg: Dict[str, Any], index: int, total: int) -> Message:
        """处理单条消息

        Args:
            msg: 原始消息数据
            index: 消息索引(从1开始)
            total: 总消息数

        Returns:
            Message: 处理后的消息对象
        """
        message_id = msg.get("message_id", "unknown")
        print(f"Processing message {index}/{total}: {message_id}")

        # 获取完整的消息内容
        try:
            full_msg = self.client.get_message_content(message_id)
        except Exception as e:
            print(
                f"WARNING: Failed to get full message content for {message_id}: {e}",
                file=sys.stderr,
            )
            full_msg = msg  # 使用原始消息数据继续处理

        # 获取表情回复
        try:
            reactions = self.client.get_message_reactions(message_id)
        except Exception as e:
            print(
                f"WARNING: Failed to get reactions for {message_id}: {e}",
                file=sys.stderr,
            )
            reactions = []

        # 提取附件信息
        msg_type = full_msg.get("msg_type", "")
        body = full_msg.get("body", {})
        content = body.get("content", "{}") if isinstance(body, dict) else "{}"
        attachments = extract_attachments_from_content(msg_type, content)

        # 下载附件
        self._download_attachments(message_id, attachments)

        # 格式化时间戳
        create_time = full_msg.get("create_time", "0")
        ts_timestamp = convert_milliseconds_to_seconds(create_time)
        ts = format_timestamp(ts_timestamp)

        # 构建消息对象
        sender_data = full_msg.get("sender", {})
        sender = Sender(
            id=sender_data.get("id", ""),
            id_type=sender_data.get("id_type", ""),
            sender_type=sender_data.get("sender_type", ""),
        )

        # 获取群聊名称
        chat_id = full_msg.get("chat_id", "")
        chat_name = self._get_chat_name(chat_id)

        # 获取用户名
        user_id = sender_data.get("id", "")
        user_id_type = sender_data.get("id_type", "open_id")
        user_name = self._get_user_name(user_id, user_id_type)

        return Message(
            chat_id=chat_id,
            space_id="",  # 飞书IM API不直接提供space_id
            thread_id=full_msg.get("thread_id", ""),
            message_id=full_msg.get("message_id", ""),
            ts=ts,
            ts_timestamp=ts_timestamp,
            sender=sender,
            body=content,
            chat_name=chat_name,
            user_name=user_name,
            mentions=full_msg.get("mentions", []),
            reactions=reactions,
            attachments=attachments,
            reply_to_id=full_msg.get("parent_id", ""),
            root_id=full_msg.get("root_id", ""),
            session_id=full_msg.get("chat_id", ""),
        )

    def process_messages(self, messages: List[Dict[str, Any]]) -> List[Message]:
        """处理消息列表

        Args:
            messages: 原始消息列表

        Returns:
            List[Message]: 处理后的消息列表
        """
        print("Processing messages...\n")
        processed_messages = []

        for i, msg in enumerate(messages, start=1):
            try:
                processed_msg = self.process_message(msg, i, len(messages))
                processed_messages.append(processed_msg)
            except Exception as e:
                print(
                    f"ERROR: processing message {msg.get('message_id', 'unknown')}: {e}",
                    file=sys.stderr,
                )
                continue

        return processed_messages

    def _download_attachments(
        self, message_id: str, attachments: List
    ) -> None:
        """下载消息中的附件

        Args:
            message_id: 消息 ID
            attachments: 附件列表(会被修改,添加 local_path)
        """
        if not attachments:
            return

        download_dir = Path(self.config.download_dir)

        for att in attachments:
            # 确定资源类型
            resource_type = "image" if att.type == "image" else "file"

            # 下载文件
            local_path = self.client.download_resource(
                message_id=message_id,
                file_key=att.file_key,
                resource_type=resource_type,
                output_dir=download_dir,
                filename=att.file_name,
            )

            # 更新附件的本地路径
            if local_path:
                att.local_path = local_path

    def _get_chat_name(self, chat_id: str) -> str:
        """获取群聊名称(带缓存)

        Args:
            chat_id: 群组 ID

        Returns:
            str: 群聊名称
        """
        if not chat_id:
            return ""

        # 检查缓存
        if chat_id in self._chat_name_cache:
            return self._chat_name_cache[chat_id]

        # 获取群聊信息
        chat_info = self.client.get_chat_info(chat_id)
        chat_name = chat_info.get("name", "")

        # 缓存结果
        self._chat_name_cache[chat_id] = chat_name
        return chat_name

    def _get_user_name(self, user_id: str, user_id_type: str) -> str:
        """获取用户名(带缓存)

        Args:
            user_id: 用户 ID (union_id)
            user_id_type: ID 类型 (应为 union_id)

        Returns:
            str: 用户名
        """
        if not user_id:
            return ""

        # 检查缓存
        if user_id in self._user_name_cache:
            return self._user_name_cache[user_id]

        # 获取用户信息 (使用 union_id)
        user_info = self.client.get_user_info(user_id, user_id_type)
        user_name = user_info.get("name", "")

        # 缓存结果
        self._user_name_cache[user_id] = user_name
        return user_name

    def export(self) -> List[Dict[str, Any]]:
        """执行完整的导出流程

        Returns:
            List[Dict[str, Any]]: 导出的消息数据(字典格式)
        """
        # 确保机器人在群组中
        self.ensure_bot_in_chat()

        # 获取消息
        raw_messages = self.fetch_messages()

        # 处理消息
        processed_messages = self.process_messages(raw_messages)

        # 转换为字典格式
        return [msg.to_dict() for msg in processed_messages]
