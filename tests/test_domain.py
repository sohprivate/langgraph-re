import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from strands_weather.domain import (  # noqa: E402
    basic_stats,
    extract_weather_summary,
    format_sources,
    summarize_forecast,
)


class ExtractWeatherSummaryTest(unittest.TestCase):
    def test_extracts_key_fields(self):
        payload = {
            "name": "Tokyo",
            "weather": [{"description": "晴れ"}],
            "main": {
                "temp": 30.0,
                "feels_like": 32.0,
                "temp_min": 28.0,
                "temp_max": 31.0,
                "humidity": 60,
                "pressure": 1005,
            },
            "wind": {"speed": 3.5},
        }
        summary = extract_weather_summary(payload)
        self.assertEqual(summary["location"], "Tokyo")
        self.assertEqual(summary["temp_c"], 30.0)
        self.assertEqual(summary["condition"], "晴れ")

    def test_missing_fields_are_none(self):
        summary = extract_weather_summary({})
        self.assertIsNone(summary["temp_c"])


class BasicStatsTest(unittest.TestCase):
    def test_stats(self):
        stats = basic_stats({"a": 10, "b": 20, "c": "x"})
        self.assertEqual(stats, {"count": 2, "mean": 15.0, "min": 10.0, "max": 20.0})

    def test_empty(self):
        self.assertEqual(basic_stats({}), {"count": 0})


class SummarizeForecastTest(unittest.TestCase):
    def test_range_and_conditions(self):
        payload = {
            "list": [
                {"main": {"temp": 25.0}, "weather": [{"description": "晴れ"}]},
                {"main": {"temp": 29.0}, "weather": [{"description": "曇り"}]},
                {"main": {"temp": 27.0}, "weather": [{"description": "晴れ"}]},
            ]
        }
        summary = summarize_forecast(payload)
        self.assertEqual(summary["temp_min_c"], 25.0)
        self.assertEqual(summary["temp_max_c"], 29.0)
        self.assertEqual(summary["conditions"], ["晴れ", "曇り"])


class FormatSourcesTest(unittest.TestCase):
    def test_markdown_links(self):
        text = format_sources([{"title": "記事", "url": "https://example.com"}])
        self.assertEqual(text, "- [記事](https://example.com)")


if __name__ == "__main__":
    unittest.main()
