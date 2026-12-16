"""CLIエントリポイント。

使い方:
    python -m strands_weather \
        --location "Tokyo,JP" \
        --query "過去5年間の首都圏における猛暑日と電力需要の関係を調べて" \
        --output report.md
"""

import argparse

from dotenv import load_dotenv

from .agent import run


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Strands weather research agent")
    parser.add_argument("--location", required=True, help='地点（例: "Tokyo,JP"）')
    parser.add_argument("--query", required=True, help="調査テーマ")
    parser.add_argument("--output", default="report.md", help="出力Markdownファイル")
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()
    report = run(args.location, args.query)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(f"# Weather Report for {args.location}\n\n")
        f.write(report + "\n")
    print(f"Report written to {args.output}")


if __name__ == "__main__":
    main()
