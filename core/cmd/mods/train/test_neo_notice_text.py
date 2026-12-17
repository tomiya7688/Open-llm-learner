import unittest

from neo_notice_text import notice_line


class NoticeLineTest(unittest.TestCase):
    # 正常系: 注意の表示と、許可された他のレベル
    def test_正常系_warn(self):
        self.assertEqual(notice_line("warn", "容量不足"), "注意(warn): 容量不足")

    def test_正常系_info(self):
        self.assertEqual(notice_line("info", "完了"), "情報(info): 完了")

    # 拒否系: 許可外のレベルと空の文面
    def test_拒否_許可外のレベル(self):
        with self.assertRaises(ValueError):
            notice_line("debug", "文面")

    def test_拒否_空の文面(self):
        with self.assertRaises(ValueError):
            notice_line("error", "  ")

    # 型違い: レベルが文字列でない
    def test_型違い_レベルが数値(self):
        with self.assertRaises(TypeError):
            notice_line(1, "文面")


if __name__ == "__main__":
    unittest.main()
