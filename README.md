# 飞书消息导出工具 (Lark Message Extractor)

一个功能完整的 Python 工具,用于导出飞书(Lark/Feishu)群聊的历史消息、附件及元数据。

## ✨ 功能特性

- 📥 **完整消息导出**: 导出指定群聊的所有历史消息,支持时间范围筛选
- 📎 **附件自动下载**: 自动识别并下载消息中的所有附件(文件、图片、音频、视频)
- 👥 **用户信息填充**: 自动获取并填充消息发送者的用户昵称 (`user_name`) 和群聊名称 (`chat_name`)
- 📝 **富文本解析**: 解析消息中的 at、图片、文本等富文本内容,统一输出为 JSON 格式
- 💾 **数据持久化**: 所有导出数据(消息、附件路径、用户名、群名)统一保存到 `output.json` 文件
- ⏱️ **时间格式转换**: 支持在 `.env` 文件中使用易读的日期时间格式(如 `2025-01-01 00:00:00`),自动转换为 API 所需的秒级时间戳
- 🎯 **智能缓存**: 对群聊名称和用户名进行缓存,减少 API 调用次数,提升性能
- 🛡️ **优雅降级**: 即使部分 API 调用失败(如获取 reactions 失败),也不会中断整体流程

## 🚀 快速开始

### 1. 环境准备

本项目使用 [`uv`](https://github.com/astral-sh/uv) 进行 Python 环境管理,提供更快的安装速度和更好的依赖管理。

```bash
# 安装 uv (如果尚未安装)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 或使用 pip 安装
pip install uv

# 克隆项目
git clone <repository-url>
cd lark-message-extractor

# 使用 uv 创建虚拟环境并安装依赖
uv venv
source .venv/bin/activate  # Linux/macOS
# 或 .venv\Scripts\activate  # Windows

# 安装项目(开发模式)
uv pip install -e .
```

**传统方式 (pip):**

如果你更喜欢使用传统的 pip:

```bash
pip install -e .
```

### 2. 飞书应用配置

#### 2.1 创建飞书应用

1. 访问 [飞书开放平台](https://open.feishu.cn/app)
2. 创建企业自建应用
3. 获取 `App ID` 和 `App Secret`

#### 2.2 配置应用权限

在应用管理后台 > 权限管理 > 开通以下**必需权限**:

**消息相关权限:**
- `im:message:readonly` - 获取单聊、群组的历史消息
- `im:message.reactions:read` - 获取消息表情回复
- `im:chat:read` / `im:chat:readonly` - 查看群聊信息
- `im:chat.members:write_only` - 将机器人添加到群组

**用户信息权限 (获取用户名的关键):**
- `contact:contact.base:readonly` - 以应用身份读取通讯录
- `contact:user.id:readonly` - 获取用户 user ID
- `contact:user.employee_id:readonly` - 获取用户员工 ID

⚠️ **重要**: 必须在飞书后台完整开通上述权限并**重新发布应用**,否则无法获取用户名。

#### 2.3 获取群聊 ID

方法一(推荐):
1. 在飞书群聊中,点击群名称 > 群设置 > 更多 > 群ID

方法二(通过 URL):
1. 在飞书网页版打开目标群聊
2. URL 中的 `oc_xxx` 即为 `chat_id`

### 3. 配置环境变量

在项目根目录创建 `.env` 文件:

```env
# 必需配置
APP_ID=cli_xxxxxxxxxxxxxxxx           # 应用 ID
APP_SECRET=xxxxxxxxxxxxxxxxxxxxxxxx   # 应用密钥
CHAT_ID=oc_xxxxxxxxxxxxxxxxxxxxxxxx   # 群聊 ID

# 可选配置
START_TIME=2025-01-01 00:00:00        # 起始时间(支持日期时间格式或时间戳)
END_TIME=2025-12-01 00:00:00          # 结束时间(支持日期时间格式或时间戳)
OUTPUT_FILE=./data/output.json        # 输出文件路径(默认: ./data/output.json)
DOWNLOAD_DIR=./data/attachments       # 附件下载目录(默认: ./data/attachments)
```

**时间格式说明:**
- 支持日期时间格式: `YYYY-MM-DD HH:MM:SS` (如 `2025-01-01 00:00:00`)
- 支持时间戳格式: 秒级时间戳字符串 (如 `1735660800`)
- 留空表示不限制时间范围

### 4. 运行导出

```bash
# 确保已激活虚拟环境
source .venv/bin/activate  # 如果使用 uv 创建的虚拟环境

# 方式1: 使用命令行工具(推荐)
lark-extractor

# 方式2: 作为模块运行
python -m lark_message_extractor.main

# 方式3: 使用 uv 运行
uv run python -m lark_message_extractor.main
```

## 📊 输出结果示例

### 导出的文件结构

```
data/
├── output.json              # 消息数据(JSON 格式)
└── attachments/             # 下载的附件
    └── 延锋文档助手 Demo PRD.docx
```

### 单条消息的 JSON 结构

```json
{
  "chat_id": "oc_0abacf424f02a75ba2bd1e6e91b67e3a",
  "space_id": "",
  "thread_id": "",
  "message_id": "om_x100b40b3d723656c0ecfba13a1f4179",
  "ts": "2025-10-22 14:28:47",
  "ts_timestamp": 1761114527,
  "sender": {
    "id": "ou_21e5937ea61486dd1835b03be5e6675d",
    "id_type": "open_id",
    "sender_type": "user"
  },
  "body": "{\"file_key\":\"file_v3_00ra_884a4188-c36d-48d2-8a17-7945c472496g\",\"file_name\":\"延锋文档助手 Demo PRD.docx\"}",
  "chat_name": "测试群1",
  "user_name": "用户788591",
  "mentions": [],
  "reactions": [],
  "attachments": [
    {
      "file_key": "file_v3_00ra_884a4188-c36d-48d2-8a17-7945c472496g",
      "type": "file",
      "file_name": "延锋文档助手 Demo PRD.docx",
      "size": 0,
      "local_path": "data/attachments/延锋文档助手 Demo PRD.docx"
    }
  ],
  "reply_to_id": "",
  "Session_id": "oc_0abacf424f02a75ba2bd1e6e91b67e3a"
}
```

### 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `chat_id` | string | 群组ID |
| `chat_name` | string | 群聊名称(自动获取) |
| `message_id` | string | 消息ID |
| `ts` | string | 格式化时间(YYYY-MM-DD HH:MM:SS) |
| `ts_timestamp` | int | 秒级时间戳 |
| `sender` | object | 发送者信息(id, id_type, sender_type) |
| `user_name` | string | 发送者用户名(自动获取) |
| `body` | string | 消息原始内容(JSON字符串) |
| `mentions` | array | @提及的用户列表 |
| `reactions` | array | 表情回复列表 |
| `attachments` | array | 附件列表(含下载后的本地路径) |
| `reply_to_id` | string | 回复的消息ID |
| `Session_id` | string | 会话ID(同chat_id) |

## 📁 项目结构

```
lark-message-extractor/
├── src/lark_message_extractor/
│   ├── __init__.py          # 包初始化和公共接口
│   ├── constants.py         # 常量定义(API端点、配置)
│   ├── exceptions.py        # 自定义异常类
│   ├── config.py            # 配置管理(环境变量、时间转换)
│   ├── models.py            # 数据模型(Message, Sender, Attachment)
│   ├── api_client.py        # 飞书 API 客户端
│   ├── utils.py             # 工具函数(时间戳转换、附件提取)
│   ├── exporter.py          # 消息导出器(核心业务逻辑)
│   └── main.py              # 程序入口点
├── data/
│   ├── output.json          # 导出的消息数据
│   └── attachments/         # 下载的附件文件
├── tests/                   # 测试文件
├── .env                     # 环境变量配置(需自行创建)
├── .gitignore              # Git 忽略规则
├── AGENTS.md               # AI 助手使用指南
├── app.manifest.json       # 飞书应用权限配置示例
├── pyproject.toml          # 项目配置(现代 Python 标准)
├── setup.py                # 安装配置(兼容旧工具链)
├── requirements.txt        # 依赖列表
└── README.md               # 本文档
```

### 核心模块说明

- **[`api_client.py`](src/lark_message_extractor/api_client.py)**: 封装所有飞书 API 调用,统一处理请求和错误
- **[`exporter.py`](src/lark_message_extractor/exporter.py)**: 实现消息导出的完整流程,包括获取消息、下载附件、获取用户名等
- **[`config.py`](src/lark_message_extractor/config.py)**: 管理环境变量配置,自动加载 `.env` 文件,支持时间格式转换
- **[`models.py`](src/lark_message_extractor/models.py)**: 定义数据模型(使用 dataclass),提供类型安全

## 🔧 高级配置

### 环境变量完整列表

| 变量名 | 必需 | 默认值 | 说明 |
|--------|------|--------|------|
| `APP_ID` | ✅ | - | 飞书应用 ID |
| `APP_SECRET` | ✅ | - | 飞书应用密钥 |
| `CHAT_ID` | ✅ | - | 要导出的群聊 ID |
| `START_TIME` | ❌ | - | 起始时间(日期时间或时间戳) |
| `END_TIME` | ❌ | - | 结束时间(日期时间或时间戳) |
| `OUTPUT_FILE` | ❌ | `./data/output.json` | 输出文件路径 |
| `DOWNLOAD_DIR` | ❌ | `./data/attachments` | 附件下载目录 |

### 代码质量工具

```bash
# 格式化代码
black src/lark_message_extractor/
isort src/lark_message_extractor/

# 代码检查
flake8 src/lark_message_extractor/ --max-line-length=120

# 类型检查
mypy src/lark_message_extractor/ --ignore-missing-imports
```

## 🐛 常见问题

### 1. `user_name` 字段为空

**原因**: 应用权限不足或未正确配置

**解决方案**:
1. 确保已在飞书后台开通 `contact:contact.base:readonly` 权限
2. 确保已在飞书后台开通 `contact:user.id:readonly` 权限
3. **重新发布应用**
4. 等待权限生效(可能需要几分钟)

### 2. 时间参数格式错误 (错误码 230001)

**原因**: 时间参数格式不正确

**解决方案**:
- 在 `.env` 文件中使用正确的格式:
  - ✅ `START_TIME=2025-01-01 00:00:00`
  - ✅ `START_TIME=1735660800`
  - ❌ `START_TIME=2025/01/01`

### 3. 机器人不在群组 (错误码 230002)

**原因**: 机器人未加入目标群组

**解决方案**:
- 工具会自动尝试将机器人添加到群组
- 或手动将机器人拉入群聊

### 4. 附件下载失败

**原因**: 文件超过 100MB 或权限不足

**解决方案**:
- 飞书 API 限制单个文件不超过 100MB
- 确保应用有读取消息的权限

## 📋 输出字段详细说明

### 消息字段 (Message)

| 字段 | 类型 | 示例 | 说明 |
|------|------|------|------|
| `chat_id` | string | `"oc_xxx"` | 群组唯一标识 |
| `chat_name` | string | `"测试群1"` | 群聊名称(自动获取) |
| `space_id` | string | `""` | 空间ID(API 不提供) |
| `thread_id` | string | `""` | 话题ID |
| `message_id` | string | `"om_xxx"` | 消息唯一标识 |
| `ts` | string | `"2025-10-22 14:28:47"` | 格式化时间 |
| `ts_timestamp` | int | `1761114527` | 秒级时间戳 |
| `sender.id` | string | `"ou_xxx"` | 发送者ID |
| `sender.id_type` | string | `"open_id"` | ID类型 |
| `sender.sender_type` | string | `"user"` | 发送者类型(user/app) |
| `user_name` | string | `"张三"` | 用户昵称(自动获取) |
| `body` | string | `"{\"text\":\"消息内容\"}"` | 消息原始内容(JSON字符串) |

### 附件字段 (Attachment)

| 字段 | 类型 | 示例 | 说明 |
|------|------|------|------|
| `file_key` | string | `"file_v3_xxx"` | 文件唯一标识 |
| `type` | string | `"file"` | 附件类型(image/file/audio/video) |
| `file_name` | string | `"文档.docx"` | 文件名 |
| `size` | int | `0` | 文件大小(字节) |
| `local_path` | string | `"data/attachments/文档.docx"` | 下载后的本地路径 |

## ��️ 技术架构

### 设计模式

- **单一职责原则**: 每个模块专注单一功能领域
- **依赖注入**: `MessageExporter` 接收 `Config` 对象,便于测试
- **数据类模式**: 使用 `@dataclass` 定义数据模型,提供类型安全
- **缓存优化**: 智能缓存群聊名称和用户名,避免重复 API 调用
- **优雅降级**: 单个消息或附件失败不影响整体流程

### 代码质量

- ✅ 通过所有 flake8 检查(0 错误)
- ✅ 完整的类型注解(mypy 兼容)
- ✅ 详细的文档字符串
- ✅ 统一的异常处理
- ✅ 模块化设计(8 个独立模块)

## 📝 开发说明

### 本地开发

**使用 uv (推荐):**

```bash
# 创建虚拟环境
uv venv
source .venv/bin/activate

# 以开发模式安装(包含开发工具)
uv pip install -e .
uv pip install black isort flake8 mypy

# 运行代码格式化
black src/lark_message_extractor/
isort src/lark_message_extractor/

# 运行代码检查
flake8 src/lark_message_extractor/ --max-line-length=120

# 类型检查
mypy src/lark_message_extractor/ --ignore-missing-imports
```

**使用传统 pip:**

```bash
# 以开发模式安装
pip install -e .
pip install black isort flake8 mypy

# 其他命令同上...
```

### 添加新功能

1. 在对应模块中添加代码
2. 更新 [`__init__.py`](src/lark_message_extractor/__init__.py) 导出新的接口
3. 运行格式化和检查工具
4. 更新 [`AGENTS.md`](AGENTS.md) 文档

## 🔗 相关文档

- [飞书开放平台](https://open.feishu.cn/)
- [获取会话历史消息 API](https://open.feishu.cn/document/server-docs/im-v1/message/list)
- [批量获取用户信息 API](https://open.feishu.cn/document/contact-v3/user/batch)
- [获取群信息 API](https://open.feishu.cn/document/server-docs/im-v1/chat/get)

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request!