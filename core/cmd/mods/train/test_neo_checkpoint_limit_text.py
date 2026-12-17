# neo_checkpoint_limit_text.limit_line の試験。正常系と拒否系を unittest で確かめる。標準ライブラリのみ。
import unittest

from neo_checkpoint_limit_text import limit_line


class LimitLineTest(unittest.TestCase):
    # 正常系: 件数と上限から仕様どおりの一行ができること
    def test_normal_example(self):
        self.assertEqual(limit_line(5, 2.0), "保持 5 件・上限 2.0GB")

    # 正常系: 上限は小数第 1 位に丸め、int の上限も受け入れること
    def test_rounds_to_one_decimal_and_accepts_int(self):
        self.assertEqual(limit_line(1, 2.46), "保持 1 件・上限 2.5GB")
        self.assertEqual(limit_line(3, 10), "保持 3 件・上限 10.0GB")

    # 拒否系: keep が 1 未満、または bool・小数の時に拒否すること
    def test_rejects_invalid_keep(self):
        with self.assertRaises(ValueError):
            limit_line(0, 2.0)
        with self.assertRaises(TypeError):
            limit_line(True, 2.0)
        with self.assertRaises(TypeError):
            limit_line(2.0, 2.0)

    # 拒否系: limit_gb が 0 以下、NaN、無限大、bool、文字列の時に拒否すること
    def test_rejects_invalid_limit(self):
        with self.assertRaises(ValueError):
            limit_line(5, 0.0)
        with self.assertRaises(ValueError):
            limit_line(5, float("nan"))
        with self.assertRaises(ValueError):
            limit_line(5, float("inf"))
        with self.assertRaises(TypeError):
            limit_line(5, True)
        with self.assertRaises(TypeError):
            limit_line(5, "2.0")


if __name__ == "__main__":
    unittest.main()
