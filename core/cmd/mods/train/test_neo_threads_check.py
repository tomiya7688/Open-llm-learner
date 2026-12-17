import unittest

from neo_threads_check import NOTE_TEXT, check_threads


class CheckThreadsTest(unittest.TestCase):
    # 正常系: 有効な範囲の値と注意文の有無を確認する

    def test_minimum_is_ok_without_note(self):
        result = check_threads(1)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["note"], "")

    def test_threshold_64_is_ok_without_note(self):
        # 64 ちょうどは注意の対象外（超えた時だけ注意する）
        result = check_threads(64)
        self.assertTrue(result["ok"])
        self.assertEqual(result["note"], "")

    def test_65_is_ok_with_note(self):
        result = check_threads(65)
        self.assertTrue(result["ok"])
        self.assertEqual(result["note"], NOTE_TEXT)

    # 境界値: 上限の前後を確認する

    def test_maximum_512_is_ok_with_note(self):
        result = check_threads(512)
        self.assertTrue(result["ok"])
        self.assertEqual(result["note"], NOTE_TEXT)

    def test_zero_is_reported_as_problem(self):
        result = check_threads(0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["note"], "")

    def test_513_is_reported_as_problem_without_note(self):
        # 範囲外は注意文を出さず、問題だけを返す
        result = check_threads(513)
        self.assertFalse(result["ok"])
        self.assertEqual(result["note"], "")

    def test_negative_is_reported_as_problem(self):
        result = check_threads(-3)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 型エラー: bool や文字列などを拒否することを確認する

    def test_bool_is_type_error(self):
        # True を 1 として受け付けると誤設定が通るため、TypeError にする
        with self.assertRaises(TypeError):
            check_threads(True)
        with self.assertRaises(TypeError):
            check_threads(False)

    def test_float_str_and_none_are_type_errors(self):
        for value in (4.0, "4", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    check_threads(value)


if __name__ == "__main__":
    unittest.main()
