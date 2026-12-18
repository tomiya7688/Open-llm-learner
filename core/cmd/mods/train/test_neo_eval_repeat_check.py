# neo_eval_repeat_check の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"評価の繰り返し回数の範囲検査、型の拒否を試験する"}}
import unittest

from neo_eval_repeat_check import neo_eval_repeat_check


class NeoEvalRepeatCheckTest(unittest.TestCase):
    # {"責務":{"NeoEvalRepeatCheckTest":"繰り返し回数の範囲検査と型の拒否を試験する"}}

    # 試験名: 1 と 20 を含む範囲内は ok になる
    def test_inside_range_is_ok(self):
        for repeat in (1, 10, 20):
            self.assertEqual(
                neo_eval_repeat_check(repeat), {"ok": True, "problems": []}
            )

    # 試験名: 範囲外の値は problems に入る
    def test_outside_range_reports_problem(self):
        for repeat in (0, 21):
            result = neo_eval_repeat_check(repeat)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 試験名: bool と int 以外の型は TypeError
    def test_rejects_bool_and_other_types(self):
        for value in (True, 2.0, "3", None):
            with self.assertRaises(TypeError):
                neo_eval_repeat_check(value)


if __name__ == "__main__":
    unittest.main()
