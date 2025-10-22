"""
配置管理模块
"""

import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from .exceptions import ConfigurationError

# 自动加载 .env 文件
env_path = Path(__file__).parent.parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)


class Config:
    """配置管理类"""

    def __init__(self):
        """从环境变量加载配置"""
        self.app_id = os.getenv("APP_ID")
        self.app_secret = os.getenv("APP_SECRET")
        self.chat_id = os.getenv("CHAT_ID")
        
        # 处理时间参数:支持时间戳字符串或日期时间格式
        start_time = os.getenv("START_TIME", "")
        end_time = os.getenv("END_TIME", "")
        
        self.start_timestamp = self._parse_time_to_timestamp(start_time)
        self.end_timestamp = self._parse_time_to_timestamp(end_time)
        self.output_file = os.getenv("OUTPUT_FILE", "")
        self.download_dir = os.getenv("DOWNLOAD_DIR", "./data/attachments")

    @staticmethod
    def _parse_time_to_timestamp(time_str: str) -> str:
        """将时间字符串转换为秒级时间戳字符串
        
        Args:
            time_str: 时间字符串,可以是:
                - 空字符串
                - 秒级时间戳字符串(如 "1735689600")
                - 日期时间格式(如 "2025-01-01 00:00:00")
        
        Returns:
            str: 秒级时间戳字符串,如果输入为空则返回空字符串
        """
        if not time_str:
            return ""
        
        # 如果已经是纯数字时间戳,直接返回
        if time_str.isdigit():
            return time_str
        
        # 尝试解析日期时间格式
        try:
            dt = datetime.strptime(time_str.strip(), "%Y-%m-%d %H:%M:%S")
            return str(int(dt.timestamp()))
        except ValueError:
            # 如果解析失败,尝试不带秒的格式
            try:
                dt = datetime.strptime(time_str.strip(), "%Y-%m-%d %H:%M")
                return str(int(dt.timestamp()))
            except ValueError:
                # 如果还是失败,抛出配置错误
                raise ConfigurationError(
                    f"Invalid time format: {time_str}. "
                    "Expected formats: 'YYYY-MM-DD HH:MM:SS' or timestamp string"
                )

    def validate(self) -> None:
        """验证必需的配置项

        Raises:
            ConfigurationError: 当必需的配置项缺失时
        """
        if not self.app_id:
            raise ConfigurationError("APP_ID is required")
        if not self.app_secret:
            raise ConfigurationError("APP_SECRET is required")
        if not self.chat_id:
            raise ConfigurationError("CHAT_ID is required")

    @classmethod
    def from_env(cls) -> "Config":
        """从环境变量创建配置实例

        Returns:
            Config: 配置实例

        Raises:
            ConfigurationError: 当必需的配置项缺失时
        """
        config = cls()
        config.validate()
        return config
