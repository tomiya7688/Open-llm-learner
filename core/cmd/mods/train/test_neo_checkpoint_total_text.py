# neo_checkpoint_total_text（U9109）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_checkpoint_total_text import checkpoint_total_text


class CheckpointTotalTextTest(unittest.TestCase):
    # GB 換算の表示、境界、範囲外と型違いの拒否を試験する

    # 試験名: 0 バイトは 0.0 GB になる
    def test_zero_bytes_is_zero_gb(self):
        self.assertEqual(checkpoint_total_text(0), "0.0 GB")

    # 試験名: 1024 の 3 乗バイトは 1.0 GB になる（1024 倍基準）
    def test_one_gib_is_one_gb(self):
        self.assertEqual(checkpoint_total_text(1024 ** 3), "1.0 GB")

    # 試験名: 小数 1 桁で丸めて表示する
    def test_fraction_is_rounded_to_one_decimal(self):
        self.assertEqual(checkpoint_total_text(1536 * 1024 ** 2), "1.5 GB")
        self.assertEqual(checkpoint_total_text(10 * 1024 ** 3), "10.0 GB")

    # 試験名: 負の値は ValueError になる
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            checkpoint_total_text(-1)

    # 試験名: bool・小数・文字列は TypeError になる
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            checkpoint_total_text(True)
        with self.assertRaises(TypeError):
            checkpoint_total_text(1.0)
        with self.assertRaises(TypeError):
            checkpoint_total_text("1024")


if __name__ == "__main__":
    unittest.main()
