# neo_eval_gate.judge の試験。正常・不正・空（0）の入力を確かめる。ネットワークは使わない。

import unittest

from neo_eval_gate import judge


# {"責務":{"JudgeTest":"judge の判定、型の確認、不正値の確認を試験する"},
#  "処理":["差あり・保留の境界を確かめる","型違いと負の標準偏差を確かめる","NaN と無限大を確かめる"]}
class JudgeTest(unittest.TestCase):

    # {"責務":{"test_clear_difference":"差が 2 × 標準偏差 より大きい時に「差あり」になることを確かめる"},
    #  "処理":["diff=5, pooled_stdev=2 で judge を呼ぶ","verdict が「差あり」か確かめる"]}
    def test_clear_difference(self):
        result = judge(5.0, 2.0)
        self.assertEqual(result["verdict"], "差あり")
        self.assertIn("差", result["reason"])

    # {"責務":{"test_negative_diff_uses_abs":"負の差も大きさで判定されることを確かめる"},
    #  "処理":["diff=-5, pooled_stdev=2 で judge を呼ぶ","verdict が「差あり」か確かめる"]}
    def test_negative_diff_uses_abs(self):
        self.assertEqual(judge(-5.0, 2.0)["verdict"], "差あり")

    # {"責務":{"test_hold_when_small":"差が小さい時に「保留」になり、理由に決まった語句を含むことを確かめる"},
    #  "処理":["diff=1, pooled_stdev=2 で judge を呼ぶ","verdict が「保留」か確かめる","reason に「反証も支持もできない」を含むか確かめる"]}
    def test_hold_when_small(self):
        result = judge(1.0, 2.0)
        self.assertEqual(result["verdict"], "保留")
        self.assertIn("反証も支持もできない", result["reason"])

    # {"責務":{"test_boundary_equal_is_hold":"差が 2 × 標準偏差 とちょうど等しい時は「保留」になることを確かめる"},
    #  "処理":["diff=4, pooled_stdev=2 で judge を呼ぶ","verdict が「保留」か確かめる"]}
    def test_boundary_equal_is_hold(self):
        self.assertEqual(judge(4.0, 2.0)["verdict"], "保留")

    # {"責務":{"test_empty_input_zero_stdev":"空に当たる 0 の入力で、差が 0 なら保留、差があれば差ありになることを確かめる"},
    #  "処理":["diff=0, pooled_stdev=0 で「保留」か確かめる","diff=0.5, pooled_stdev=0 で「差あり」か確かめる"]}
    def test_empty_input_zero_stdev(self):
        self.assertEqual(judge(0.0, 0.0)["verdict"], "保留")
        self.assertEqual(judge(0.5, 0.0)["verdict"], "差あり")

    # {"責務":{"test_int_inputs_accepted":"int の入力も受け付けることを確かめる"},
    #  "処理":["diff=10, pooled_stdev=1 で judge を呼ぶ","verdict が「差あり」か確かめる"]}
    def test_int_inputs_accepted(self):
        self.assertEqual(judge(10, 1)["verdict"], "差あり")

    # {"責務":{"test_negative_stdev_raises":"負の標準偏差が ValueError になることを確かめる"},
    #  "処理":["pooled_stdev=-1 で judge を呼ぶ","ValueError が出るか確かめる"]}
    def test_negative_stdev_raises(self):
        with self.assertRaises(ValueError):
            judge(1.0, -1.0)

    # {"責務":{"test_type_errors":"数値でない入力と bool が TypeError になることを確かめる"},
    #  "処理":["文字列、None、bool を diff と pooled_stdev に渡す","TypeError が出るか確かめる"]}
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            judge("1.0", 2.0)
        with self.assertRaises(TypeError):
            judge(1.0, None)
        with self.assertRaises(TypeError):
            judge(True, 2.0)
        with self.assertRaises(TypeError):
            judge(1.0, False)

    # {"責務":{"test_nan_and_inf_raise":"NaN と無限大が ValueError になることを確かめる"},
    #  "処理":["NaN と無限大を diff と pooled_stdev に渡す","ValueError が出るか確かめる"]}
    def test_nan_and_inf_raise(self):
        with self.assertRaises(ValueError):
            judge(float("nan"), 1.0)
        with self.assertRaises(ValueError):
            judge(1.0, float("inf"))


if __name__ == "__main__":
    unittest.main()
