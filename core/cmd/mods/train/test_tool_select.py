# tool_select の試験（U665）
import unittest

import agent
import tool_select

TOOLS = [
    {"name": "weather", "description": "weather forecast for a city, temperature and rain"},
    {"name": "calc", "description": "arithmetic calculator for sums and products"},
]


class ToolSelectTest(unittest.TestCase):
    # {"責務":{"test_picks_closest":"説明文に近い道具が選ばれる"}}
    def test_picks_closest(self):
        self.assertEqual(tool_select.select_tool("what is the weather forecast in Tokyo", TOOLS)["name"], "weather")
        self.assertEqual(tool_select.select_tool("calculator for a sum", TOOLS)["name"], "calc")
        top2 = tool_select.select_tool("weather forecast", TOOLS, k=2, min_score=0.0)
        self.assertEqual([r["name"] for r in top2][0], "weather")

    # {"責務":{"test_empty":"道具が空なら None"}}
    def test_empty(self):
        self.assertIsNone(tool_select.select_tool("anything", []))

    # {"責務":{"test_below_floor":"下限未満なら None"}}
    def test_below_floor(self):
        self.assertIsNone(tool_select.select_tool("zzzz qqqq", TOOLS))
        self.assertIsNone(tool_select.select_tool("weather forecast", TOOLS, min_score=1.1))

    # {"責務":{"test_invalid":"不正な入力は ValueError"}}
    def test_invalid(self):
        bad = [
            ("q", "notlist"),
            ("q", [{"name": "", "description": "d"}]),
            ("q", [{"name": "a", "description": "d"}, {"name": "a", "description": "e"}]),
            ("q", [{"name": "a", "description": 1}]),
            ("", TOOLS),
            ("   ", TOOLS),
        ]
        for q, t in bad:
            with self.assertRaises(ValueError):
                tool_select.select_tool(q, t)
        with self.assertRaises(ValueError):
            tool_select.select_tool("q", TOOLS, k=0)

    # {"責務":{"test_agent_plan":"agent_run は tool_catalog があり選ばれた時だけ selected_tool を付ける"}}
    def test_agent_plan(self):
        self.assertEqual(agent.plan_tool_hint("weather forecast in Tokyo", TOOLS), "weather")
        self.assertIsNone(agent.plan_tool_hint("weather forecast", None))
        self.assertIsNone(agent.plan_tool_hint("zzzz qqqq", TOOLS))


if __name__ == "__main__":
    unittest.main()
