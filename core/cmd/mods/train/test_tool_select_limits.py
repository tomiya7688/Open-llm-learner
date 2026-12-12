# 道具選択の入力の上限・下限の試験（U677）。k は 1 以上の整数、question は空を拒否し 2000 字まで。
# {"責務":{"module":"select_tool の k（下限 1・整数）と question（空を拒否・2000 字の上限）の境界を確かめる"},
#  "処理":["k の 0・負・bool・文字列・小数・None を拒否するか確かめる","k が大きい時は道具の数で頭打ちになり、k=1 は辞書・2 以上は一覧を返すか確かめる","question の空・空白・None・文字列でない値を拒否するか確かめる","question の 2000 字ちょうどは通り、2001 字は ValueError になるか確かめる"],
#  "補足":"k に仕様上の上限は無い（道具の数で頭打ち）。上限を新しく足すことはしない"}
import unittest

import tool_select

TOOLS = [
    {"name": "weather", "description": "今日の天気と気温を調べる"},
    {"name": "timer", "description": "タイマーを設定する"},
    {"name": "translate", "description": "文章を別の言語に翻訳する"},
]


class ToolSelectLimitsTest(unittest.TestCase):
    # {"責務":{"ToolSelectLimitsTest":"select_tool の k と question の境界を確かめる"}}

    def test_k_below_one_or_not_int_is_refused(self):
        for k in (0, -1, True, False, "2", 1.5, None):
            with self.subTest(k=k):
                with self.assertRaises(ValueError):
                    tool_select.select_tool("天気", TOOLS, k=k)

    def test_k_one_returns_dict_and_larger_k_returns_list(self):
        one = tool_select.select_tool("今日の天気と気温を調べる", TOOLS, k=1)
        self.assertIsInstance(one, dict)
        self.assertEqual(one["name"], "weather")
        many = tool_select.select_tool("今日の天気と気温を調べる", TOOLS, k=2, min_score=0.0)
        self.assertIsInstance(many, list)
        self.assertLessEqual(len(many), 2)
        self.assertEqual(many[0]["name"], "weather")

    def test_huge_k_is_capped_by_number_of_tools(self):
        # k に上限は無いが、返るのは道具の数までになる
        res = tool_select.select_tool("今日の天気と気温を調べる", TOOLS, k=1000, min_score=0.0)
        self.assertIsInstance(res, list)
        self.assertEqual(len(res), len(TOOLS))

    def test_empty_question_is_refused(self):
        for q in ("", "   ", "\n\t", None, 3, ["天気"]):
            with self.subTest(question=q):
                with self.assertRaises(ValueError):
                    tool_select.select_tool(q, TOOLS)

    def test_question_length_limit_is_2000_chars(self):
        limit = tool_select.MAX_QUESTION_CHARS
        self.assertEqual(limit, 2000)
        exact = "天" * limit
        self.assertIsNotNone(tool_select.select_tool(exact, TOOLS, min_score=-1.0))
        with self.assertRaises(ValueError):
            tool_select.select_tool("天" * (limit + 1), TOOLS)

    def test_no_tools_and_low_score_return_none(self):
        self.assertIsNone(tool_select.select_tool("天気", []))
        self.assertIsNone(tool_select.select_tool("天気", [], k=3))
        self.assertIsNone(tool_select.select_tool("zzzz qqqq", TOOLS, k=1, min_score=0.99))


if __name__ == "__main__":
    unittest.main()
