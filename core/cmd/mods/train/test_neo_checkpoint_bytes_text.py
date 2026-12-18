import unittest

from neo_checkpoint_bytes_text import neo_checkpoint_bytes_text


class TestNeoCheckpointBytesText(unittest.TestCase):
    # 正常系: 0 バイトと 1 MB ちょうどの表示を確かめる
    def test_zero_and_one_mb(self):
        self.assertEqual(neo_checkpoint_bytes_text(0), "0.0 MB")
        self.assertEqual(neo_checkpoint_bytes_text(1024 * 1024), "1.0 MB")

    # 正常系: 小数 1 桁の四捨五入（.5 は切り上げ）を確かめる
    def test_rounding_half_up(self):
        mb = 1024 * 1024
        # 0.25 MB ちょうどは小数 1 桁の .5 なので切り上げて 0.3 MB
        self.assertEqual(neo_checkpoint_bytes_text(mb // 4), "0.3 MB")
        # 1.05 MB ＝ 1101004.8 バイト。1101005 バイトから 1.1 MB、1101004 バイトは 1.0 MB
        self.assertEqual(neo_checkpoint_bytes_text(1101005), "1.1 MB")
        self.assertEqual(neo_checkpoint_bytes_text(1101004), "1.0 MB")
        self.assertEqual(neo_checkpoint_bytes_text(mb * 5 // 2), "2.5 MB")

    # 正常系: 大きな値も整数演算で正しく表示する
    def test_large_value(self):
        self.assertEqual(neo_checkpoint_bytes_text(530 * 1024 * 1024), "530.0 MB")

    # 異常系: bool と非整数は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_checkpoint_bytes_text(True)
        with self.assertRaises(TypeError):
            neo_checkpoint_bytes_text(1.0)
        with self.assertRaises(TypeError):
            neo_checkpoint_bytes_text("1")

    # 異常系: 負の値は ValueError
    def test_negative_value_error(self):
        with self.assertRaises(ValueError):
            neo_checkpoint_bytes_text(-1)


if __name__ == "__main__":
    unittest.main()
