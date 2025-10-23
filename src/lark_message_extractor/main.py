"""
飞书消息导出工具主入口
"""

import sys
from pathlib import Path

from .config import Config
from .exceptions import LarkExtractorError
from .exporter import MessageExporter
from .output_writers import CSVWriter, JSONWriter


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

        # 输出处理结果
        print(f"\n=== Successfully processed {len(messages)} messages ===\n")

        # 如果配置了输出文件,则保存到文件
        if config.output_file:
            output_path = Path(config.output_file)

            # 保存 JSON 格式
            json_writer = JSONWriter(output_path)
            json_writer.write(messages)
            print(f"JSON saved to: {output_path.absolute()}")

            # 保存 CSV 格式
            csv_path = output_path.with_suffix(".csv")
            csv_writer = CSVWriter(csv_path)
            csv_writer.write(messages)
            print(f"CSV saved to: {csv_path.absolute()}")

        print("\n执行完毕")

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
