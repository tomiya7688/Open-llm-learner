# tool_select の引数生成と自動実行の試験（U811・U812）
import unittest

import tool_select

TOOLS = [
    {"name": "weather", "description": "weather forecast for a city, temperature and rain",
     "params": [{"name": "city", "type": "string"}, {"name": "days", "type": "integer", "default": 1}]},
    {"name": "calc", "description": "arithmetic calculator for sums and products",
     "params": [{"name": "a", "type": "integer"}, {"name": "b", "type": "integer"}]},
]


class AutoRunTest(unittest.TestCase):
    # {"責務":{"test_args":"引用と数字から引数を取り、既定値を使う"}}
    def test_args(self):
        self.assertEqual(tool_select.generate_args("weather in 「Tokyo」 for 3 days", TOOLS[0]), {"city": "Tokyo", "days": 3})
        self.assertEqual(tool_select.generate_args('weather in "Osaka"', TOOLS[0]), {"city": "Osaka", "days": 1})
        self.assertEqual(tool_select.generate_args("sum 2 and 40", TOOLS[1]), {"a": 2, "b": 40})

    # {"責務":{"test_missing_required":"必須が取れなければ ValueError"}}
    def test_missing_required(self):
        with self.assertRaises(ValueError):
            tool_select.generate_args("weather please", TOOLS[0])
        with self.assertRaises(ValueError):
            tool_select.generate_args("sum 2", TOOLS[1])

    # {"責務":{"test_not_called_by_default":"auto_run=False では呼ばれず結果も従来どおり"}}
    def test_not_called_by_default(self):
        calls = []
        reg = {"weather": lambda **kw: calls.append(kw), "calc": lambda **kw: calls.append(kw)}
        r = tool_select.select_tool("calculator for a sum 1 2", TOOLS, registry=reg)
        self.assertEqual(set(r), {"name", "score"})
        self.assertEqual(calls, [])

    # {"責務":{"test_auto_run":"auto_run=True で結果が返る"}}
    def test_auto_run(self):
        reg = {"weather": lambda city, days: "%s:%d" % (city, days), "calc": lambda a, b: a + b}
        r = tool_select.select_tool("calculator for a sum 2 40", TOOLS, auto_run=True, registry=reg)
        self.assertEqual(r, {"tool": "calc", "args": {"a": 2, "b": 40}, "result": 42})

    # {"責務":{"test_unregistered":"未登録の道具は ValueError"}}
    def test_unregistered(self):
        with self.assertRaises(ValueError):
            tool_select.select_tool("calculator for a sum 2 40", TOOLS, auto_run=True, registry={"weather": lambda **k: 1})
        with self.assertRaises(ValueError):
            tool_select.select_tool("calculator for a sum 2 40", TOOLS, auto_run=True)


if __name__ == "__main__":
    unittest.main()
