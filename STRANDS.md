# Strands構成への作り直し（旧PR #2のロジック移植）

2025年5月のPR #2「Add weather data agent」のロジックを拾い、
Strands Agents SDK構成で作り直したものです。

## 対応表

| 旧PR #2 | Strands構成 |
| --- | --- |
| `WeatherAgent`（OpenWeatherMap取得） | `@tool get_current_weather` / `get_forecast` |
| `SearchAgent`（Tavily検索） | `@tool search_documents` |
| `AnalysisAgent`（pandasで基本統計量） | `domain.py` の純粋関数（依存なし・テスト可能） |
| `ReportAgent`（旧OpenAI APIで要約） | Strandsエージェント自身が要約（Bedrockモデル） |
| `main.py` が4クラスを順に呼ぶ | 1体のエージェントがツール選択と順序を判断 |

依存も `openai / anthropic / pandas` が不要になり、
`strands-agents / requests / python-dotenv` だけになりました。

## 使い方

```bash
pip install -r requirements.txt
cp .env.example .env   # WEATHER_API_KEY と TAVILY_API_KEY を入力

python -m strands_weather \
    --location "Tokyo,JP" \
    --query "過去5年間の首都圏における猛暑日と電力需要の関係を調べて" \
    --output report.md
```

APIキーが未設定のツールはエラーを返し、エージェントは
取得できた範囲で正直に報告します（数値の捏造防止をプロンプトで明示）。

## テスト

```bash
python -m unittest discover tests
```

## 次のステップ

このエージェントは、そのまま Amazon Bedrock AgentCore Runtime に
載せられます。手順は sohprivate/strands-handson のハンズオンを参照してください。
