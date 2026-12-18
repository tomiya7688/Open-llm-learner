# neo_eval_sample_count_check_u9381（U9381）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"評価の件数の範囲検査、型の拒否を試験する"}}
import unittest

from neo_eval_sample_count_check_u9381 import neo_eval_sample_count_check_u9381


class NeoEvalSampleCountCheckU9381Test(unittest.TestCase):
    # {"責務":{"NeoEvalSampleCountCheckU9381Test":"件数の範囲検査と型の拒否を試験する"}}

    # 試験名: 範囲の両端と中央の値は ok になる
    def test_inside_range_is_ok(self):
        for count in (1, 500, 1000000):
            self.assertEqual(
                neo_eval_sample_count_check_u9381(count), {"ok": True, "problems": []}
            )

    # 試験名: 範囲外の値は problems に入る
    def test_outside_range_reports_problem(self):
        for count in (0, -1, 1000001):
            result = neo_eval_sample_count_check_u9381(count)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 試験名: bool と int 以外の型は TypeError
    def test_rejects_bool_and_other_types(self):
        for value in (True, False, 1.0, "10", None):
            with self.assertRaises(TypeError):
                neo_eval_sample_count_check_u9381(value)


if __name__ == "__main__":
    unittest.main()
