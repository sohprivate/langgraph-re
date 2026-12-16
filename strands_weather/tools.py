"""Strandsツール群。

旧PR #2 の WeatherAgent / SearchAgent を、クラスではなく
`@tool` 関数として再構成したもの。APIキーが無い場合は
例外ではなくエラー辞書を返し、エージェントがその旨を報告できるようにする。
"""

import os
from typing import Any

import requests
from strands import tool

from .domain import extract_weather_summary, summarize_forecast

OPENWEATHER_BASE = "https://api.openweathermap.org/data/2.5"
TAVILY_URL = "https://api.tavily.com/search"


@tool
def get_current_weather(location: str) -> dict[str, Any]:
    """指定地点の現在の天気を取得する。

    Args:
        location: 地点名（例: "Tokyo,JP"）
    """
    api_key = os.getenv("WEATHER_API_KEY")
    if not api_key:
        return {"error": "WEATHER_API_KEY が未設定です"}
    response = requests.get(
        f"{OPENWEATHER_BASE}/weather",
        params={"q": location, "appid": api_key, "units": "metric", "lang": "ja"},
        timeout=10,
    )
    response.raise_for_status()
    return extract_weather_summary(response.json())


@tool
def get_forecast(location: str) -> dict[str, Any]:
    """指定地点の5日間予報の要約（気温範囲・天気の種類）を取得する。

    Args:
        location: 地点名（例: "Tokyo,JP"）
    """
    api_key = os.getenv("WEATHER_API_KEY")
    if not api_key:
        return {"error": "WEATHER_API_KEY が未設定です"}
    response = requests.get(
        f"{OPENWEATHER_BASE}/forecast",
        params={"q": location, "appid": api_key, "units": "metric", "lang": "ja"},
        timeout=10,
    )
    response.raise_for_status()
    return summarize_forecast(response.json())


@tool
def search_documents(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """調査テーマに関連する文書をTavilyで検索する。

    Args:
        query: 検索クエリ
        max_results: 最大取得件数
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return [{"error": "TAVILY_API_KEY が未設定です"}]
    response = requests.post(
        TAVILY_URL,
        json={"api_key": api_key, "query": query, "max_results": max_results},
        timeout=10,
    )
    response.raise_for_status()
    return [
        {"title": r.get("title"), "url": r.get("url"), "content": r.get("content")}
        for r in response.json().get("results", [])
    ]
