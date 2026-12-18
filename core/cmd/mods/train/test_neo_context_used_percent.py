import unittest

from neo_context_used_percent import neo_context_used_percent


# 正常系の試験
class TestNeoContextUsedPercent(unittest.TestCase):
    # 使用量 0 は 0%
    def test_zero_used(self):
        self.assertEqual(neo_context_used_percent(0, 100), "文脈 0%")

    # 半分は 50%
    def test_half(self):
        self.assertEqual(neo_context_used_percent(50, 100), "文脈 50%")

    # 1 ÷ 3 は 33%（整数切捨て）
    def test_truncates_down(self):
        self.assertEqual(neo_context_used_percent(1, 3), "文脈 33%")

    # 2 ÷ 3 は 66%（切上げしない）
    def test_truncates_not_round(self):
        self.assertEqual(neo_context_used_percent(2, 3), "文脈 66%")

    # 使用量と最大が同じなら 100%
    def test_full(self):
        self.assertEqual(neo_context_used_percent(100, 100), "文脈 100%")

    # 最大を超えても 100% で止まる
    def test_capped_at_100(self):
        self.assertEqual(neo_context_used_percent(150, 100), "文脈 100%")

    # 199 ÷ 200 は 99.5 → 99
    def test_just_below_full(self):
        self.assertEqual(neo_context_used_percent(199, 200), "文脈 99%")

    # 1 ÷ 1000 は 0.1 → 0
    def test_small_ratio_is_zero(self):
        self.assertEqual(neo_context_used_percent(1, 1000), "文脈 0%")


# 異常系の試験
class TestNeoContextUsedPercentErrors(unittest.TestCase):
    # 負の使用量は ValueError
    def test_negative_used_value_error(self):
        with self.assertRaises(ValueError):
            neo_context_used_percent(-1, 10)

    # 最大 0 は ValueError
    def test_zero_maximum_value_error(self):
        with self.assertRaises(ValueError):
            neo_context_used_percent(0, 0)

    # 負の最大は ValueError
    def test_negative_maximum_value_error(self):
        with self.assertRaises(ValueError):
            neo_context_used_percent(1, -5)

    # 小数の使用量は TypeError
    def test_float_used_type_error(self):
        with self.assertRaises(TypeError):
            neo_context_used_percent(1.5, 10)

    # 小数の最大は TypeError
    def test_float_maximum_type_error(self):
        with self.assertRaises(TypeError):
            neo_context_used_percent(1, 10.0)

    # bool の使用量は TypeError
    def test_bool_used_type_error(self):
        with self.assertRaises(TypeError):
            neo_context_used_percent(True, 10)

    # bool の最大は TypeError
    def test_bool_maximum_type_error(self):
        with self.assertRaises(TypeError):
            neo_context_used_percent(1, True)

    # None の使用量は TypeError
    def test_none_used_type_error(self):
        with self.assertRaises(TypeError):
            neo_context_used_percent(None, 10)

    # 文字列の最大は TypeError
    def test_str_maximum_type_error(self):
        with self.assertRaises(TypeError):
            neo_context_used_percent(5, "10")


if __name__ == "__main__":
    unittest.main()
