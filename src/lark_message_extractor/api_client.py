"""
飞书 API 客户端模块
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from .constants import (API_ENDPOINTS, DEFAULT_HEADERS, DEFAULT_PAGE_SIZE,
                        ERROR_CODE_MESSAGE_RECALLED)
from .exceptions import (APIError, AuthenticationError, BotNotInChatError,
                         MessageNotFoundError)


class LarkAPIClient:
    """飞书 API 客户端"""

    def __init__(self, app_id: str, app_secret: str):
        """初始化 API 客户端

        Args:
            app_id: 应用 ID
            app_secret: 应用密钥
        """
        self.app_id = app_id
        self.app_secret = app_secret
        self._access_token: Optional[str] = None

    @property
    def access_token(self) -> str:
        """获取访问令牌,如果未设置则自动获取

        Returns:
            str: 访问令牌

        Raises:
            AuthenticationError: 认证失败时
        """
        if not self._access_token:
            self._access_token = self.get_tenant_access_token()
        return self._access_token

    def _make_request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """发送 HTTP 请求的通用方法

        Args:
            method: HTTP 方法 (GET, POST 等)
            url: 请求 URL
            headers: 请求头
            **kwargs: 其他请求参数

        Returns:
            Dict[str, Any]: 响应数据

        Raises:
            APIError: API 请求失败时
        """
        request_headers = DEFAULT_HEADERS.copy()
        if headers:
            request_headers.update(headers)

        try:
            print(f"{method.upper()}: {url}")
            if "json" in kwargs:
                print(f"Request payload: {json.dumps(kwargs['json'])}\n")
            if "params" in kwargs:
                print(f"Params: {json.dumps(kwargs['params'])}\n")

            response = requests.request(method, url, headers=request_headers, **kwargs)
            response.raise_for_status()

            result = response.json()
            print(f"Response: {json.dumps(result)}\n")

            if result.get("code", 0) != 0:
                raise APIError(
                    result.get("msg", "unknown error"),
                    code=result.get("code", 0),
                )

            return result

        except requests.RequestException as e:
            print(f"ERROR: Request failed: {e}", file=sys.stderr)
            if hasattr(e, "response") and e.response is not None:
                print(f"Response: {e.response.text}", file=sys.stderr)
            raise APIError(str(e))

    def get_tenant_access_token(self) -> str:
        """获取 tenant_access_token

        Returns:
            str: 访问令牌

        Raises:
            AuthenticationError: 认证失败时
        """
        try:
            result = self._make_request(
                "POST",
                API_ENDPOINTS["tenant_access_token"],
                json={
                    "app_id": self.app_id,
                    "app_secret": self.app_secret,
                },
            )
            return result["tenant_access_token"]
        except APIError as e:
            raise AuthenticationError(f"Failed to get access token: {e}")

    def check_bot_in_chat(self, chat_id: str) -> bool:
        """检查机器人是否在指定群组中

        Args:
            chat_id: 群组 ID

        Returns:
            bool: 是否在群中

        Raises:
            APIError: API 请求失败时
        """
        url = API_ENDPOINTS["check_bot_in_chat"].format(chat_id=chat_id)
        headers = {"Authorization": f"Bearer {self.access_token}"}

        try:
            result = self._make_request("GET", url, headers=headers)
            return result["data"]["is_in_chat"]
        except APIError as e:
            print(f"ERROR: checking bot in chat: {e}", file=sys.stderr)
            raise

    def add_bot_to_chat(self, chat_id: str) -> None:
        """将机器人添加到群组中

        Args:
            chat_id: 群组 ID

        Raises:
            BotNotInChatError: 添加失败时
        """
        url = API_ENDPOINTS["add_bot_to_chat"].format(chat_id=chat_id)
        headers = {"Authorization": f"Bearer {self.access_token}"}

        try:
            self._make_request(
                "POST",
                url,
                headers=headers,
                json={"id_list": [self.app_id]},
            )
        except APIError as e:
            raise BotNotInChatError(f"Failed to add bot to chat: {e}")

    def get_chat_messages(
        self,
        chat_id: str,
        start_time: str = "",
        end_time: str = "",
    ) -> List[Dict[str, Any]]:
        """获取会话历史消息

        Args:
            chat_id: 会话 ID
            start_time: 起始时间戳(秒级字符串)
            end_time: 结束时间戳(秒级字符串)

        Returns:
            List[Dict[str, Any]]: 消息列表

        Raises:
            APIError: API 请求失败时
        """
        url = API_ENDPOINTS["messages"]
        headers = {"Authorization": f"Bearer {self.access_token}"}

        all_messages = []
        page_token = None

        while True:
            params = {
                "container_id_type": "chat",
                "container_id": chat_id,
                "sort_type": "ByCreateTimeAsc",
                "page_size": DEFAULT_PAGE_SIZE,
                "user_id_type": "union_id",  # 指定返回 union_id
            }

            # 只有在提供了时间参数时才添加到查询参数中
            if start_time:
                params["start_time"] = start_time
            if end_time:
                params["end_time"] = end_time
            if page_token:
                params["page_token"] = page_token

            result = self._make_request("GET", url, headers=headers, params=params)

            data = result.get("data", {})
            items = data.get("items", [])
            all_messages.extend(items)

            if not data.get("has_more", False):
                break
            page_token = data.get("page_token")

        return all_messages

    def get_message_content(self, message_id: str) -> Dict[str, Any]:
        """获取指定消息的内容

        Args:
            message_id: 消息 ID

        Returns:
            Dict[str, Any]: 消息内容

        Raises:
            MessageNotFoundError: 消息未找到时
            APIError: API 请求失败时
        """
        url = API_ENDPOINTS["message_detail"].format(message_id=message_id)
        headers = {"Authorization": f"Bearer {self.access_token}"}

        result = self._make_request("GET", url, headers=headers)

        items = result.get("data", {}).get("items", [])
        if not items:
            raise MessageNotFoundError(f"Message {message_id} not found")

        return items[0]

    def get_message_reactions(self, message_id: str) -> List[Dict[str, Any]]:
        """获取消息表情回复

        Args:
            message_id: 消息 ID

        Returns:
            List[Dict[str, Any]]: 表情回复列表

        Raises:
            APIError: API 请求失败时(消息被撤回除外)
        """
        url = API_ENDPOINTS["message_reactions"].format(message_id=message_id)
        headers = {"Authorization": f"Bearer {self.access_token}"}

        try:
            result = self._make_request("GET", url, headers=headers)
            return result.get("data", {}).get("items", [])
        except APIError as e:
            # 如果消息被撤回,返回空列表而不是抛出异常
            if e.code == ERROR_CODE_MESSAGE_RECALLED:
                return []
            raise

    def download_resource(
        self,
        message_id: str,
        file_key: str,
        resource_type: str,
        output_dir: Path,
        filename: str,
    ) -> Optional[str]:
        """下载消息中的资源文件

        Args:
            message_id: 消息 ID
            file_key: 文件 key
            resource_type: 资源类型 (image 或 file)
            output_dir: 输出目录
            filename: 文件名

        Returns:
            Optional[str]: 下载成功返回文件路径,失败返回 None

        Raises:
            APIError: API 请求失败时
        """
        url = API_ENDPOINTS["message_resource"].format(
            message_id=message_id, file_key=file_key
        )
        headers = {"Authorization": f"Bearer {self.access_token}"}
        params = {"type": resource_type}

        try:
            print(f"Downloading resource: {filename}")
            response = requests.get(url, headers=headers, params=params, stream=True)
            response.raise_for_status()

            # 创建输出目录
            output_dir.mkdir(parents=True, exist_ok=True)

            # 保存文件
            file_path = output_dir / filename
            with open(file_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            print(f"Downloaded: {file_path}")
            return str(file_path)

        except requests.RequestException as e:
            print(
                f"WARNING: Failed to download {filename}: {e}",
                file=sys.stderr,
            )
            return None

    def get_chat_info(self, chat_id: str) -> Dict[str, Any]:
        """获取群聊信息

        Args:
            chat_id: 群组 ID

        Returns:
            Dict[str, Any]: 群聊信息

        Raises:
            APIError: API 请求失败时
        """
        url = API_ENDPOINTS["chat_info"].format(chat_id=chat_id)
        headers = {"Authorization": f"Bearer {self.access_token}"}

        try:
            result = self._make_request("GET", url, headers=headers)
            return result.get("data", {})
        except APIError as e:
            print(
                f"WARNING: Failed to get chat info for {chat_id}: {e}", file=sys.stderr
            )
            return {}

    def get_user_info(
        self, user_id: str, user_id_type: str = "open_id"
    ) -> Dict[str, Any]:
        """获取用户信息(使用 GET /users/batch 接口)

        Args:
            user_id: 用户 ID
            user_id_type: ID 类型 (open_id/user_id/union_id)

        Returns:
            Dict[str, Any]: 用户信息(包含 name 字段)

        Raises:
            APIError: API 请求失败时
        """
        try:
            # 使用 GET /users/batch 接口
            url = API_ENDPOINTS["batch_user_info"]
            headers = {"Authorization": f"Bearer {self.access_token}"}
            params = {"user_ids": user_id, "user_id_type": user_id_type}

            result = self._make_request("GET", url, headers=headers, params=params)
            items = result.get("data", {}).get("items", [])

            if items:
                return items[0]
            return {}

        except APIError as e:
            print(
                f"WARNING: Failed to get user info for {user_id}: {e}", file=sys.stderr
            )
            return {}
