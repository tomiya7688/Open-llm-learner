# neo_repeat_penalty_check_u8989（U8989）の試験。標準ライブラリの unittest だけを使う。
# {"責務": {"module": "繰り返しの罰の範囲検査を、正常系・範囲境界・型エラーで試験する"}}
import unittest

from neo_repeat_penalty_check_u8989 import neo_repeat_penalty_check_u8989


class NeoRepeatPenaltyCheckTest(unittest.TestCase):
    # {"責務": {"NeoRepeatPenaltyCheckTest": "繰り返しの罰の検査結果と拒否する入力を試験する"}}

    # 試験名: 範囲内の罰は ok になる
    def test_inside_range_is_ok(self):
        # 1.1 の通常の値は ok になる
        self.assertEqual(neo_repeat_penalty_check_u8989(1.1), {"ok": True, "problems": []})

    # 試験名: 両端の 1.0 と 2.0 は ok になる（境界）
    def test_boundaries_are_ok(self):
        # 1.0 と 2.0 はどちらも範囲に含まれる
        self.assertTrue(neo_repeat_penalty_check_u8989(1.0)["ok"])
        self.assertTrue(neo_repeat_penalty_check_u8989(2.0)["ok"])

    # 試験名: 範囲外の罰は problems に理由が入る
    def test_outside_range_reports_problem(self):
        # 0.9 と 2.01 は範囲外として扱う
        expected = {"ok": False, "problems": ["繰り返しの罰が範囲外"]}
        self.assertEqual(neo_repeat_penalty_check_u8989(0.9), expected)
        self.assertEqual(neo_repeat_penalty_check_u8989(2.01), expected)

    # 試験名: 数値でない値は TypeError になる
    def test_non_number_raises_type_error(self):
        # 文字列、None、bool は数値として扱わず TypeError になる
        with self.assertRaises(TypeError):
            neo_repeat_penalty_check_u8989("1.1")
        with self.assertRaises(TypeError):
            neo_repeat_penalty_check_u8989(None)
        with self.assertRaises(TypeError):
            neo_repeat_penalty_check_u8989(True)


if __name__ == "__main__":
    unittest.main()
