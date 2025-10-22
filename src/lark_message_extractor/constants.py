"""
常量定义模块
"""

# API 基础 URL
LARK_API_BASE_URL = "https://open.feishu.cn/open-apis"

# API 端点
API_ENDPOINTS = {
    "tenant_access_token": f"{LARK_API_BASE_URL}/auth/v3/tenant_access_token/internal",
    "check_bot_in_chat": f"{LARK_API_BASE_URL}/im/v1/chats/{{chat_id}}/members/is_in_chat",
    "add_bot_to_chat": f"{LARK_API_BASE_URL}/im/v1/chats/{{chat_id}}/members",
    "messages": f"{LARK_API_BASE_URL}/im/v1/messages",
    "message_detail": f"{LARK_API_BASE_URL}/im/v1/messages/{{message_id}}",
    "message_reactions": f"{LARK_API_BASE_URL}/im/v1/messages/{{message_id}}/reactions",
    "message_resource": f"{LARK_API_BASE_URL}/im/v1/messages/{{message_id}}/resources/{{file_key}}",
    "chat_info": f"{LARK_API_BASE_URL}/im/v1/chats/{{chat_id}}",
    "user_info": f"{LARK_API_BASE_URL}/contact/v3/users/{{user_id}}",
    "batch_user_info": f"{LARK_API_BASE_URL}/contact/v3/users/batch",
}

# HTTP 请求配置
DEFAULT_HEADERS = {"Content-Type": "application/json; charset=utf-8"}

# 分页配置
DEFAULT_PAGE_SIZE = 50

# 错误码
ERROR_CODE_MESSAGE_RECALLED = 234043  # 消息被撤回

# 消息类型
MSG_TYPE_IMAGE = "image"
MSG_TYPE_FILE = "file"
MSG_TYPE_POST = "post"
MSG_TYPE_AUDIO = "audio"
MSG_TYPE_MEDIA = "media"

# 文件扩展名
FILE_EXTENSIONS = {
    MSG_TYPE_IMAGE: "jpg",
    MSG_TYPE_AUDIO: "mp3",
    MSG_TYPE_MEDIA: "mp4",
}

# 时间戳转换因子
MILLISECONDS_TO_SECONDS = 1000
