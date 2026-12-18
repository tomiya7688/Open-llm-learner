import unittest

from neo_effective_batch_text import neo_effective_batch_text


class NeoEffectiveBatchTextTest(unittest.TestCase):
    # 正常系: 積の表示を確認する

    def test_product_is_shown(self):
        self.assertEqual(neo_effective_batch_text(4, 8), "実効バッチ 32")

    def test_single_values_give_same_number(self):
        self.assertEqual(neo_effective_batch_text(1, 1), "実効バッチ 1")

    def test_one_accumulation_keeps_micro_batch(self):
        self.assertEqual(neo_effective_batch_text(16, 1), "実効バッチ 16")

    def test_one_micro_batch_keeps_accumulation(self):
        self.assertEqual(neo_effective_batch_text(1, 64), "実効バッチ 64")

    def test_large_values_are_multiplied(self):
        self.assertEqual(neo_effective_batch_text(128, 256), "実効バッチ 32768")

    def test_order_does_not_change_result(self):
        self.assertEqual(neo_effective_batch_text(3, 5), neo_effective_batch_text(5, 3))

    def test_returns_string(self):
        self.assertIsInstance(neo_effective_batch_text(2, 2), str)

    def test_prefix_is_fixed(self):
        self.assertTrue(neo_effective_batch_text(7, 7).startswith("実効バッチ "))

    # 異常系: 型違いと範囲外を確認する

    def test_rejects_float_micro(self):
        with self.assertRaises(TypeError):
            neo_effective_batch_text(2.0, 2)

    def test_rejects_float_accum(self):
        with self.assertRaises(TypeError):
            neo_effective_batch_text(2, 2.0)

    def test_rejects_bool_micro(self):
        with self.assertRaises(TypeError):
            neo_effective_batch_text(True, 2)

    def test_rejects_bool_accum(self):
        with self.assertRaises(TypeError):
            neo_effective_batch_text(2, False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_effective_batch_text("2", 2)

    def test_rejects_zero_micro(self):
        with self.assertRaises(ValueError):
            neo_effective_batch_text(0, 1)

    def test_rejects_negative_accum(self):
        with self.assertRaises(ValueError):
            neo_effective_batch_text(1, -2)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_effective_batch_text(None, 1)


if __name__ == "__main__":
    unittest.main()
