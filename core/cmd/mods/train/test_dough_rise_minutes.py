import unittest

from dough_rise_minutes import dough_rise_minutes


class DoughRiseMinutesTest(unittest.TestCase):
    # 代表的な値で、式 60 × 2^((25 − 室温) ÷ 10) と整数への四捨五入を確かめる
    def test_normal_values(self):
        self.assertEqual(dough_rise_minutes(25)["値"], 60)
        self.assertEqual(dough_rise_minutes(15)["値"], 120)
        self.assertEqual(dough_rise_minutes(35)["値"], 30)
        self.assertEqual(dough_rise_minutes(5)["値"], 240)
        # 60 × 2^0.5 = 84.85… は 85 に四捨五入する
        self.assertEqual(dough_rise_minutes(20)["値"], 85)

    # 負の値や範囲外の入力は ValueError
    def test_out_of_range_raises(self):
        for room in [4, 41, -10, 0, True, "25"]:
            with self.assertRaises(ValueError):
                dough_rise_minutes(room)

    # 結果は int で、表示は分を表す整数の形
    def test_result_type_and_display(self):
        result = dough_rise_minutes(25)
        self.assertIsInstance(result["値"], int)
        self.assertEqual(result["表示"], "60 分")


if __name__ == "__main__":
    unittest.main()
