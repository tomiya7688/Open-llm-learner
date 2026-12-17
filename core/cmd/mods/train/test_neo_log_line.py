import unittest

from neo_log_line import log_line


class LogLineTest(unittest.TestCase):
    # 正常系: 角括弧付きの時刻と本文の結合
    def test_正常系_時刻と本文(self):
        self.assertEqual(log_line("10:00", "開始"), "[10:00] 開始")

    def test_正常系_本文に記号を含んでも通る(self):
        self.assertEqual(log_line("09:05", "a=1, b=2"), "[09:05] a=1, b=2")

    # 拒否系: 空白のみの本文と改行を含む本文
    def test_拒否_空白のみの本文(self):
        with self.assertRaises(ValueError):
            log_line("10:00", "   ")

    def test_拒否_改行を含む本文(self):
        with self.assertRaises(ValueError):
            log_line("10:00", "1行目\n2行目")

    # 型違い: 時刻が文字列でない
    def test_型違い_時刻が数値(self):
        with self.assertRaises(TypeError):
            log_line(10, "開始")


if __name__ == "__main__":
    unittest.main()
