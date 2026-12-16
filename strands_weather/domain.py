"""気象データの純粋ロジック。

旧PR #2 の AnalysisAgent（pandasで基本統計量）が担っていた部分を、
依存なしでテストできる形に切り出したもの。
"""

from typing import Any


def extract_weather_summary(payload: dict[str, Any]) -> dict[str, Any]:
    """OpenWeatherMapの現在天気レスポンスから要点だけを取り出す。"""
    main = payload.get("main", {})
    weather = (payload.get("weather") or [{}])[0]
    wind = payload.get("wind", {})
    return {
        "location": payload.get("name"),
        "condition": weather.get("description"),
        "temp_c": main.get("temp"),
        "feels_like_c": main.get("feels_like"),
        "temp_min_c": main.get("temp_min"),
        "temp_max_c": main.get("temp_max"),
        "humidity_pct": main.get("humidity"),
        "pressure_hpa": main.get("pressure"),
        "wind_speed_ms": wind.get("speed"),
    }


def basic_stats(values: dict[str, Any]) -> dict[str, float]:
    """数値項目だけを対象に、件数・平均・最小・最大を返す。"""
    numbers = [float(v) for v in values.values() if isinstance(v, (int, float))]
    if not numbers:
        return {"count": 0}
    return {
        "count": len(numbers),
        "mean": round(sum(numbers) / len(numbers), 2),
        "min": min(numbers),
        "max": max(numbers),
    }


def summarize_forecast(payload: dict[str, Any]) -> dict[str, Any]:
    """5日/3時間予報から、気温の範囲と代表的な天気を取り出す。"""
    entries = payload.get("list", [])
    temps = [
        e["main"]["temp"]
        for e in entries
        if isinstance(e.get("main", {}).get("temp"), (int, float))
    ]
    conditions = [
        (e.get("weather") or [{}])[0].get("description")
        for e in entries
    ]
    return {
        "entries": len(entries),
        "temp_min_c": min(temps) if temps else None,
        "temp_max_c": max(temps) if temps else None,
        "conditions": sorted({c for c in conditions if c}),
    }


def format_sources(results: list[dict[str, Any]]) -> str:
    """検索結果をMarkdownの出典リストにする。"""
    lines = []
    for r in results:
        title = r.get("title") or "(無題)"
        url = r.get("url") or ""
        lines.append(f"- [{title}]({url})" if url else f"- {title}")
    return "\n".join(lines)
