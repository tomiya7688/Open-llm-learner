import unittest

from neo_throughput_text_u8803 import neo_throughput_text_u8803


class NeoThroughputTextU8803Test(unittest.TestCase):
    # 正常系: 毎分換算と整数切捨てを確認する

    def test_converts_to_per_minute(self):
        self.assertEqual(neo_throughput_text_u8803(120, 60.0), "毎分 120 件")
        self.assertEqual(neo_throughput_text_u8803(10, 30.0), "毎分 20 件")

    def test_floors_result(self):
        self.assertEqual(neo_throughput_text_u8803(1, 7.0), "毎分 8 件")
        self.assertEqual(neo_throughput_text_u8803(0, 5.0), "毎分 0 件")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_count_and_nonpositive_elapsed(self):
        with self.assertRaises(ValueError):
            neo_throughput_text_u8803(-1, 10.0)
        with self.assertRaises(ValueError):
            neo_throughput_text_u8803(1, 0.0)
        with self.assertRaises(ValueError):
            neo_throughput_text_u8803(1, float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_throughput_text_u8803(True, 10.0)
        with self.assertRaises(TypeError):
            neo_throughput_text_u8803(1, True)
        with self.assertRaises(TypeError):
            neo_throughput_text_u8803(1.0, 10.0)


if __name__ == "__main__":
    unittest.main()
