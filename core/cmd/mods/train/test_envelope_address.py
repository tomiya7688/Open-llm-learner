"""envelope_address の試験（U4205）。"""

import unittest

from envelope_address import envelope_lines


class EnvelopeAddressTest(unittest.TestCase):
    # 試験: 郵便番号を三桁のハイフンで整える
    def test_郵便番号を三桁のハイフンで整える(self):
        result = envelope_lines("山田 花子", "1234567", "東京都千代田区1-1")
        self.assertEqual(result, ["123-4567", "東京都千代田区1-1", "山田 花子 様"])
        # すでにハイフンがあっても同じ形になる
        result = envelope_lines("山田 花子", "123-4567", "東京都千代田区1-1")
        self.assertEqual(result[0], "123-4567")

    # 試験: 郵便番号が七桁の半角数字でなければ ValueError
    def test_郵便番号が不正ならValueError(self):
        with self.assertRaises(ValueError):
            envelope_lines("山田", "123-456", "住所")
        with self.assertRaises(ValueError):
            envelope_lines("山田", "１２３４５６７", "住所")
        with self.assertRaises(ValueError):
            envelope_lines("山田", "123_4567", "住所")

    # 試験: 氏名や住所が空なら ValueError
    def test_氏名や住所が空ならValueError(self):
        with self.assertRaises(ValueError):
            envelope_lines(" ", "1234567", "住所")
        with self.assertRaises(ValueError):
            envelope_lines("山田", "1234567", "")


if __name__ == "__main__":
    unittest.main()
