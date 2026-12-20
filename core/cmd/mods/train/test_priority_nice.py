# nice_for の対応表・未知の文字列・型エラーを確かめる unittest。
# 実行: cd core/cmd/mods/train && python3 -m unittest test_priority_nice -q
import unittest

from priority_nice import nice_for


# 優先度と nice 値の対応、および異常入力の扱いを確かめるテストケースの集まり。
class PriorityNiceTest(unittest.TestCase):
    # 「低」は nice 値 10 を返すことを確かめる。
    def test_low_returns_10(self):
        self.assertEqual(nice_for("低"), 10)

    # 「標準」は nice 値 0 を返すことを確かめる。
    def test_standard_returns_0(self):
        self.assertEqual(nice_for("標準"), 0)

    # 「高」は nice 値 -5 を返すことを確かめる。
    def test_high_returns_minus_5(self):
        self.assertEqual(nice_for("高"), -5)

    # 戻り値が int であることを確かめる。
    def test_return_type_is_int(self):
        for level in ("低", "標準", "高"):
            self.assertIsInstance(nice_for(level), int)

    # 表にない文字列は ValueError になることを確かめる。
    def test_unknown_string_raises_value_error(self):
        for level in ("", "中", "low", "High", " 高", "高 "):
            with self.subTest(level=level):
                with self.assertRaises(ValueError):
                    nice_for(level)

    # str でない値は ValueError になることを確かめる。
    def test_non_string_raises_value_error(self):
        for level in (None, 1, -5, 0.0, ["高"], ("低",), "高".encode("utf-8")):
            with self.subTest(level=level):
                with self.assertRaises(ValueError):
                    nice_for(level)


if __name__ == "__main__":
    unittest.main()
