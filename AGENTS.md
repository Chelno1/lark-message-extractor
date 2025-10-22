# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## 项目结构

- **标准 Python 包**: 采用 `src/` 布局,包名为 `lark_message_extractor`
- **模块化设计**: 代码按职责分为多个模块:
  - [`constants.py`](src/lark_message_extractor/constants.py) - 常量和配置
  - [`exceptions.py`](src/lark_message_extractor/exceptions.py) - 自定义异常
  - [`config.py`](src/lark_message_extractor/config.py) - 配置管理
  - [`models.py`](src/lark_message_extractor/models.py) - 数据模型
  - [`api_client.py`](src/lark_message_extractor/api_client.py) - API 客户端
  - [`utils.py`](src/lark_message_extractor/utils.py) - 工具函数
  - [`exporter.py`](src/lark_message_extractor/exporter.py) - 导出器类
  - [`main.py`](src/lark_message_extractor/main.py) - 入口点

## 运行命令

```bash
# 开发模式安装
pip install -e .

# 运行工具
lark-extractor

# 或直接运行模块
python -m lark_message_extractor.main
```

## 代码质量工具

```bash
# 格式化代码
black src/lark_message_extractor/
isort src/lark_message_extractor/

# 代码检查
flake8 src/lark_message_extractor/ --max-line-length=120

# 类型检查
mypy src/lark_message_extractor/ --ignore-missing-imports
```

## 项目特定配置

- **环境变量**: 必需: `APP_ID`, `APP_SECRET`, `CHAT_ID`; 可选: `START_TIMESTAMP`, `END_TIMESTAMP`
- **时间戳转换**: 飞书 API 的 `create_time` 是毫秒级,使用 [`utils.convert_milliseconds_to_seconds()`](src/lark_message_extractor/utils.py:33) 转换
- **错误处理**: 使用自定义异常类 (见 [`exceptions.py`](src/lark_message_extractor/exceptions.py)),消息撤回错误码 234043 在 [`api_client.py:259`](src/lark_message_extractor/api_client.py:259) 中静默处理

## 飞书 API 特定约定

- **API 端点**: 所有端点集中定义在 [`constants.py:9`](src/lark_message_extractor/constants.py:9)
- **时间参数**: 必须是秒级时间戳字符串,空值时不添加到请求 (见 [`api_client.py:208-212`](src/lark_message_extractor/api_client.py:208))
- **parent_id 映射**: 在 [`exporter.py:130`](src/lark_message_extractor/exporter.py:130) 中映射为 `reply_to_id`
- **space_id**: API 不提供,在 [`exporter.py:119`](src/lark_message_extractor/exporter.py:119) 中设为空字符串

## 架构设计模式

- **单一职责**: 每个模块负责单一功能领域
- **依赖注入**: `MessageExporter` 接收 `Config` 对象,便于测试
- **数据类**: 使用 dataclass 定义数据模型,提供类型安全
- **错误处理**: 统一的异常层次结构,优雅降级策略