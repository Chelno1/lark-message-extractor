"""
飞书消息导出工具主入口
"""

import csv
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from .config import Config
from .exceptions import LarkExtractorError
from .exporter import MessageExporter


def main() -> None:
    """主函数:导出飞书消息和资源"""
    print("执行开始...\n")

    try:
        # 加载并验证配置
        config = Config.from_env()

        # 创建导出器
        exporter = MessageExporter(config)

        # 执行导出
        messages = exporter.export()

        # 准备 JSON 输出
        json_output = json.dumps(messages, ensure_ascii=False, indent=2)

        # 输出到控制台
        print("=== Exported Messages ===\n")
        print(json_output)
        print(f"\nSuccessfully processed {len(messages)} messages")

        # 如果配置了输出文件,则保存到文件
        if config.output_file:
            output_path = Path(config.output_file)
            # 创建父目录(如果不存在)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 保存 JSON 格式
            output_path.write_text(json_output, encoding="utf-8")
            print(f"JSON saved to: {output_path.absolute()}")
            
            # 同时保存 CSV 格式
            csv_path = output_path.with_suffix(".csv")
            _save_as_csv(messages, csv_path)
            print(f"CSV saved to: {csv_path.absolute()}")

        print("执行完毕")

    except LarkExtractorError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nOperation cancelled by user", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"UNEXPECTED ERROR: {e}", file=sys.stderr)
        sys.exit(1)


def _save_as_csv(messages: List[Dict[str, Any]], csv_path: Path) -> None:
    """将消息数据保存为 CSV 格式
    
    Args:
        messages: 消息列表
        csv_path: CSV 文件路径
    """
    if not messages:
        return
    
    # 定义 CSV 列
    fieldnames = [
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
    
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for msg in messages:
            # 展平消息数据以适应 CSV 格式
            sender = msg.get("sender", {})
            attachments = msg.get("attachments", [])
            
            # 生成附件各字段的列表字符串(用分号分隔)
            attachment_file_keys = "; ".join(
                [att.get("file_key", "") for att in attachments]
            )
            attachment_types = "; ".join(
                [att.get("type", "") for att in attachments]
            )
            attachment_file_names = "; ".join(
                [att.get("file_name", "") for att in attachments]
            )
            attachment_sizes = "; ".join(
                [str(att.get("size", "")) for att in attachments]
            )
            attachment_local_paths = "; ".join(
                [att.get("local_path", "") for att in attachments]
            )
            
            row = {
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
                "attachment_file_keys": attachment_file_keys,
                "attachment_types": attachment_types,
                "attachment_file_names": attachment_file_names,
                "attachment_sizes": attachment_sizes,
                "attachment_local_paths": attachment_local_paths,
                "reply_to_id": msg.get("reply_to_id", ""),
                "root_id": msg.get("root_id", ""),
                "Session_id": msg.get("Session_id", ""),
            }
            
            writer.writerow(row)


if __name__ == "__main__":
    main()
