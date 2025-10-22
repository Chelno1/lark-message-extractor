"""
自定义异常模块
"""


class LarkExtractorError(Exception):
    """基础异常类"""

    pass


class AuthenticationError(LarkExtractorError):
    """认证失败异常"""

    pass


class BotNotInChatError(LarkExtractorError):
    """机器人不在群组异常"""

    pass


class APIError(LarkExtractorError):
    """API 请求失败异常"""

    def __init__(self, message: str, code: int = 0):
        super().__init__(message)
        self.code = code


class MessageNotFoundError(LarkExtractorError):
    """消息未找到异常"""

    pass


class ConfigurationError(LarkExtractorError):
    """配置错误异常"""

    pass
