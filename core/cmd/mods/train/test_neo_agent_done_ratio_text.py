# neo_agent_done_ratio_text（U9265）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"完了率の四捨五入（半分は切り上げ）、範囲外の拒否、型の拒否を試験する"}}
import unittest

from neo_agent_done_ratio_text import neo_agent_done_ratio_text


class NeoAgentDoneRatioTextTest(unittest.TestCase):
    # {"責務":{"NeoAgentDoneRatioTextTest":"neo_agent_done_ratio_text の表示と拒否する入力を試験する"}}

    # 試験名: 割り切れる比率は正しく表示される
    def test_exact_ratios(self):
        self.assertEqual(neo_agent_done_ratio_text(0, 5), "完了 0%")
        self.assertEqual(neo_agent_done_ratio_text(1, 2), "完了 50%")
        self.assertEqual(neo_agent_done_ratio_text(5, 5), "完了 100%")

    # 試験名: 割り切れない比率は四捨五入される
    def test_rounds_to_nearest_integer(self):
        self.assertEqual(neo_agent_done_ratio_text(1, 3), "完了 33%")
        self.assertEqual(neo_agent_done_ratio_text(2, 3), "完了 67%")

    # 試験名: ちょうど半分の小数は切り上げられる
    def test_half_rounds_up(self):
        # 1/8 は 12.5% なので 13% になる
        self.assertEqual(neo_agent_done_ratio_text(1, 8), "完了 13%")

    # 試験名: 完了が全体を超えると ValueError になる
    def test_done_over_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_done_ratio_text(3, 2)

    # 試験名: 全体が 1 未満、または完了が負だと ValueError になる
    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_done_ratio_text(0, 0)
        with self.assertRaises(ValueError):
            neo_agent_done_ratio_text(-1, 3)

    # 試験名: int 以外（bool と小数を含む）は TypeError になる
    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_done_ratio_text(True, 2)
        with self.assertRaises(TypeError):
            neo_agent_done_ratio_text(1, 2.0)


if __name__ == "__main__":
    unittest.main()
