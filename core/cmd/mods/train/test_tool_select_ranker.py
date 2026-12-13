# tool_select の学習した選択器の試験（U803）
import unittest

import tool_select

TOOLS = [
    {"name": "weather", "description": "weather forecast for a city, temperature and rain"},
    {"name": "calc", "description": "arithmetic calculator for sums and products"},
    {"name": "search", "description": "web search for documents and news articles"},
]
EXAMPLES = [
    {"question": "will it rain in Tokyo tomorrow", "tool_name": "weather"},
    {"question": "temperature forecast for the city", "tool_name": "weather"},
    {"question": "add these numbers and multiply", "tool_name": "calc"},
    {"question": "calculator for a sum of products", "tool_name": "calc"},
    {"question": "find news articles about robots", "tool_name": "search"},
    {"question": "search the web for documents", "tool_name": "search"},
]


class ToolSelectRankerTest(unittest.TestCase):
    # {"責務":{"test_trained_top1":"学習データの質問で正解が 1 位になり、結果が降順"}}
    def test_trained_top1(self):
        model = tool_select.train_ranker(EXAMPLES, TOOLS)
        for ex in EXAMPLES:
            ranked = tool_select.rerank_tools(ex["question"], TOOLS, model)
            self.assertEqual(ranked[0]["name"], ex["tool_name"])
            self.assertEqual([r["score"] for r in ranked], sorted((r["score"] for r in ranked), reverse=True))
            self.assertEqual(len(ranked), len(TOOLS))

    # {"責務":{"test_deterministic":"同じ入力なら同じ重み"}}
    def test_deterministic(self):
        self.assertEqual(tool_select.train_ranker(EXAMPLES, TOOLS), tool_select.train_ranker(EXAMPLES, TOOLS))

    # {"責務":{"test_default_unchanged":"select_tool は学習や再順位付けの影響を受けない"}}
    def test_default_unchanged(self):
        q = "what is the weather forecast in Tokyo"
        before = tool_select.select_tool(q, TOOLS, k=3, min_score=0.0)
        model = tool_select.train_ranker(EXAMPLES, TOOLS)
        tool_select.rerank_tools(q, TOOLS, model)
        self.assertEqual(tool_select.select_tool(q, TOOLS, k=3, min_score=0.0), before)
        self.assertEqual(tool_select.select_tool(q, TOOLS)["name"], "weather")

    # {"責務":{"test_rejects":"空の候補・未知の道具名・版や形状の不一致は ValueError"}}
    def test_rejects(self):
        model = tool_select.train_ranker(EXAMPLES, TOOLS)
        with self.assertRaises(ValueError):
            tool_select.rerank_tools("weather", [], model)
        with self.assertRaises(ValueError):
            tool_select.rerank_tools("", TOOLS, model)
        with self.assertRaises(ValueError):
            tool_select.train_ranker([{"question": "x y", "tool_name": "nope"}], TOOLS)
        with self.assertRaises(ValueError):
            tool_select.train_ranker([], TOOLS)
        with self.assertRaises(ValueError):
            tool_select.train_ranker(EXAMPLES, [])
        with self.assertRaises(ValueError):
            tool_select.rerank_tools("weather", TOOLS, dict(model, version=99))
        with self.assertRaises(ValueError):
            tool_select.rerank_tools("weather", TOOLS, dict(model, dim=8))
        with self.assertRaises(ValueError):
            tool_select.rerank_tools("weather", TOOLS, dict(model, weights=model["weights"][:-1]))
        with self.assertRaises(ValueError):
            tool_select.rerank_tools("weather", TOOLS, "bad")


if __name__ == "__main__":
    unittest.main()
