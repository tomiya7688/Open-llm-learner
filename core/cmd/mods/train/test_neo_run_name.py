import unittest

from neo_run_name import run_name


class RunNameTest(unittest.TestCase):
    # 正常系: 3桁の0埋めと、1000以上の桁伸ばしを確かめる
    def test_正常系_3桁0埋め(self):
        self.assertEqual(run_name("20261217", 3), "run-20261217-003")

    def test_正常系_1000以上はそのまま(self):
        self.assertEqual(run_name("20261217", 1000), "run-20261217-1000")

    # 拒否系: 日付の形の不正と連番の範囲外
    def test_拒否_日付の桁数不正(self):
        with self.assertRaises(ValueError):
            run_name("2026121", 1)

    def test_拒否_連番が0(self):
        with self.assertRaises(ValueError):
            run_name("20261217", 0)

    # 型違い: 文字列でない日付と bool の連番
    def test_型違い_bool連番は拒否(self):
        with self.assertRaises(TypeError):
            run_name("20261217", True)


if __name__ == "__main__":
    unittest.main()
