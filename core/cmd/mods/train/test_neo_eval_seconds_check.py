# neo_eval_seconds_check の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"評価時間の範囲検査、型の拒否を試験する"}}
import unittest

from neo_eval_seconds_check import neo_eval_seconds_check


class NeoEvalSecondsCheckTest(unittest.TestCase):
    # {"責務":{"NeoEvalSecondsCheckTest":"評価時間の範囲検査と型の拒否を試験する"}}

    # 試験名: 0 と 86400 を含む範囲内は ok になる
    def test_inside_range_is_ok(self):
        for seconds in (0.0, 1.5, 86400.0):
            self.assertEqual(
                neo_eval_seconds_check(seconds), {"ok": True, "problems": []}
            )

    # 試験名: 範囲外と NaN は problems に入る
    def test_outside_range_and_nan_report_problem(self):
        for seconds in (-0.1, 86400.1, float("inf"), float("nan")):
            result = neo_eval_seconds_check(seconds)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 試験名: float 以外の型は TypeError
    def test_rejects_int_bool_and_other_types(self):
        for value in (10, True, "10.0", None):
            with self.assertRaises(TypeError):
                neo_eval_seconds_check(value)


if __name__ == "__main__":
    unittest.main()
