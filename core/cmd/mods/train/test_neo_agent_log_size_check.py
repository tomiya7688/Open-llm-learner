# neo_agent_log_size_check（U9199）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"記録の行数と上限の比較、範囲と型の検査を試験する"}}
import unittest

from neo_agent_log_size_check import neo_agent_log_size_check


class NeoAgentLogSizeCheckTest(unittest.TestCase):
    # 正常系: 上限以下なら ok、超えたら「記録が多すぎる」

    def test_few_lines_is_ok(self):
        self.assertEqual(neo_agent_log_size_check(3, 10), {"ok": True, "problems": []})

    def test_zero_lines_is_ok(self):
        self.assertTrue(neo_agent_log_size_check(0, 1)["ok"])

    # 境界: 上限ちょうどは ok、一行超えると問題

    def test_equal_to_limit_is_ok(self):
        self.assertEqual(neo_agent_log_size_check(10, 10), {"ok": True, "problems": []})

    def test_one_over_limit_is_too_many(self):
        self.assertEqual(
            neo_agent_log_size_check(11, 10),
            {"ok": False, "problems": ["記録が多すぎる"]},
        )

    # 範囲外は ValueError

    def test_negative_lines_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_log_size_check(-1, 10)

    def test_limit_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_log_size_check(0, 0)

    # 型エラー: int 以外や bool は TypeError

    def test_float_lines_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_log_size_check(1.0, 10)

    def test_bool_limit_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_log_size_check(1, True)


if __name__ == "__main__":
    unittest.main()
