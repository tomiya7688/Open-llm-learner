# neo_idle_mode.should_idle の試験。正常系と拒否系を unittest で確かめる。標準ライブラリのみ。
import unittest

from neo_idle_mode import should_idle


class ShouldIdleTest(unittest.TestCase):
    # 正常系: 無応答の秒数が移行の秒数以上なら True、未満なら False になること
    def test_threshold_comparison(self):
        self.assertTrue(should_idle(600.0, 300.0))
        self.assertTrue(should_idle(300, 300))
        self.assertFalse(should_idle(299.9, 300.0))

    # 正常系: 無応答が 0 秒なら移行しないこと
    def test_zero_idle_does_not_idle(self):
        self.assertFalse(should_idle(0, 1.5))

    # 拒否系: 無応答の秒数が負、NaN、無限大の時に ValueError にすること
    def test_rejects_invalid_idle_seconds(self):
        with self.assertRaises(ValueError):
            should_idle(-1.0, 300.0)
        with self.assertRaises(ValueError):
            should_idle(float("nan"), 300.0)
        with self.assertRaises(ValueError):
            should_idle(float("inf"), 300.0)

    # 拒否系: 移行の秒数が 0 以下、または bool・文字列の時に拒否すること
    def test_rejects_invalid_threshold_and_type(self):
        with self.assertRaises(ValueError):
            should_idle(10.0, 0.0)
        with self.assertRaises(ValueError):
            should_idle(10.0, float("inf"))
        with self.assertRaises(TypeError):
            should_idle(True, 300.0)
        with self.assertRaises(TypeError):
            should_idle(10.0, "300")


if __name__ == "__main__":
    unittest.main()
