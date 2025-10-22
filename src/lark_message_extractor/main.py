"""
飞书消息导出工具主入口
"""

import json
import sys
from pathlib import Path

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
            # 写入文件
            output_path.write_text(json_output, encoding="utf-8")
            print(f"Messages saved to: {output_path.absolute()}")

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


if __name__ == "__main__":
    main()
