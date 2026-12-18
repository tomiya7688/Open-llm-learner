import unittest

from neo_cpu_reserve_text import neo_cpu_reserve_text


class TestNeoCpuReserveText(unittest.TestCase):
    # 正常系: 残すコアが 1 以上なら空けておく表示
    def test_reserve_cores(self):
        self.assertEqual(neo_cpu_reserve_text(2), "2 コアを空けておく")

    # 境界: 0 は全コアを使う表示
    def test_zero_uses_all(self):
        self.assertEqual(neo_cpu_reserve_text(0), "全コアを使う")

    # 境界: 大きな値もそのまま表示する
    def test_large_value(self):
        self.assertEqual(neo_cpu_reserve_text(16), "16 コアを空けておく")

    # 型エラー: bool・float・文字列は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_cpu_reserve_text(True)
        with self.assertRaises(TypeError):
            neo_cpu_reserve_text(1.0)
        with self.assertRaises(TypeError):
            neo_cpu_reserve_text("2")

    # 範囲外（負の数）は ValueError
    def test_negative_error(self):
        with self.assertRaises(ValueError):
            neo_cpu_reserve_text(-1)


if __name__ == "__main__":
    unittest.main()
