"""
Lark Message Extractor

A tool to export Lark (Feishu) chat messages and resources via API.
"""

__version__ = "0.1.0"

from .api_client import LarkAPIClient
from .config import Config
from .exceptions import (APIError, AuthenticationError, BotNotInChatError,
                         ConfigurationError, LarkExtractorError,
                         MessageNotFoundError)
from .exporter import MessageExporter
from .main import main
from .models import Attachment, Message, Sender
from .output_writers import CSVWriter, JSONWriter

__all__ = [
    # Main entry point
    "main",
    # Core classes
    "LarkAPIClient",
    "Config",
    "MessageExporter",
    # Data models
    "Message",
    "Sender",
    "Attachment",
    # Output writers
    "JSONWriter",
    "CSVWriter",
    # Exceptions
    "LarkExtractorError",
    "AuthenticationError",
    "BotNotInChatError",
    "APIError",
    "MessageNotFoundError",
    "ConfigurationError",
]
