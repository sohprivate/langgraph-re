"""Strandsエージェント本体。

旧PR #2 では Weather / Search / Analysis / Report の4クラスを
main.py が順番に呼んでいた。Strands構成では、ツールを持つ
1体のエージェントが順序と要約を自分で判断する。
"""

import os

from strands import Agent

from .tools import get_current_weather, get_forecast, search_documents

SYSTEM_PROMPT = """あなたは気象データのリサーチアシスタントです。
与えられた地点と調査テーマについて、次の手順で日本語のレポートを書いてください。

1. get_current_weather と get_forecast で気象データを取得する
2. search_documents でテーマに関連する文書を調べる
3. 数値を根拠に考察し、出典URLを末尾に列挙する

ツールがエラーを返した場合は、その旨を正直に報告し、
取得できた情報の範囲で答えてください。数値を捏造しないでください。"""


def build_agent() -> Agent:
    """環境変数 BEDROCK_MODEL_ID があればモデルを差し替える。"""
    kwargs = {
        "system_prompt": SYSTEM_PROMPT,
        "tools": [get_current_weather, get_forecast, search_documents],
    }
    model_id = os.getenv("BEDROCK_MODEL_ID")
    if model_id:
        from strands.models import BedrockModel

        kwargs["model"] = BedrockModel(
            model_id=model_id,
            region_name=os.getenv("AWS_REGION", "ap-northeast-1"),
        )
    return Agent(**kwargs)


def run(location: str, query: str) -> str:
    """地点とテーマを受け取り、Markdownレポート本文を返す。"""
    agent = build_agent()
    prompt = f"地点: {location}\n調査テーマ: {query}"
    return str(agent(prompt))
