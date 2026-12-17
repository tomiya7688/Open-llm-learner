import unittest

from neo_count_pair_text import count_pair_line


class CountPairLineTest(unittest.TestCase):
    # 正常系: 通常の件数と、0件を含む件数
    def test_正常系_通常の件数(self):
        self.assertEqual(count_pair_line(3, 1), "成功 3・失敗 1")

    def test_正常系_0件(self):
        self.assertEqual(count_pair_line(0, 0), "成功 0・失敗 0")

    # 拒否系: 負の件数
    def test_拒否_失敗が負(self):
        with self.assertRaises(ValueError):
            count_pair_line(1, -1)

    def test_拒否_成功が負(self):
        with self.assertRaises(ValueError):
            count_pair_line(-2, 0)

    # 型違い: bool は int 扱いしない
    def test_型違い_bool(self):
        with self.assertRaises(TypeError):
            count_pair_line(True, 0)


if __name__ == "__main__":
    unittest.main()
