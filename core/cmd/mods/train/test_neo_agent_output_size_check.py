# neo_agent_output_size_check（U9249）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"手順の出力の長さの上限判定と型の検査を試験する"}}
import unittest

from neo_agent_output_size_check import neo_agent_output_size_check


class NeoAgentOutputSizeCheckTest(unittest.TestCase):
    # 正常系: 8000 文字以下は ok

    def test_short_output_is_ok(self):
        self.assertEqual(neo_agent_output_size_check("abc"), {"ok": True, "problems": []})

    def test_empty_output_is_ok(self):
        self.assertTrue(neo_agent_output_size_check("")["ok"])

    # 境界: 8000 文字ちょうどは ok、1 文字超えると問題

    def test_exactly_limit_is_ok(self):
        self.assertEqual(neo_agent_output_size_check("a" * 8000), {"ok": True, "problems": []})

    def test_one_over_limit_is_problem(self):
        self.assertEqual(
            neo_agent_output_size_check("a" * 8001),
            {"ok": False, "problems": ["出力が長すぎる"]},
        )

    # 型違いは TypeError（None を含む）

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_output_size_check(None)

    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_output_size_check(10)


if __name__ == "__main__":
    unittest.main()
