"""donation_log の試験。"""

import unittest

from donation_log import donation_totals


class TestDonationLog(unittest.TestCase):
    # 同じ名前の金額を合計し、名前の順に返す
    def test_同じ名前の金額を合計し名前の順に返す(self):
        rows = [("佐藤", 1000), ("田中", 3000), ("佐藤", 500), ("鈴木", 2000), ("田中", 1000)]
        self.assertEqual(
            donation_totals(rows),
            [("佐藤", 1500), ("田中", 4000), ("鈴木", 2000)],
        )

    # 空の一覧は空の list を返す
    def test_空の一覧は空のlistを返す(self):
        self.assertEqual(donation_totals([]), [])

    # 金額が 0 の行も合計に含める
    def test_金額が0の行も合計に含める(self):
        self.assertEqual(donation_totals([("A", 0), ("A", 0)]), [("A", 0)])

    # 元の一覧は変更しない
    def test_元の一覧は変更しない(self):
        rows = [("B", 1), ("A", 2)]
        donation_totals(rows)
        self.assertEqual(rows, [("B", 1), ("A", 2)])

    # 不正な入力は ValueError で拒否する
    def test_不正な入力はValueErrorで拒否する(self):
        bad_cases = [
            [("A", -1)],         # 負の金額
            [("A", 1.5)],        # 小数
            [("A", "1000")],     # 文字列の金額
            [("A", True)],       # bool は金額として扱わない
            [("", 1000)],        # 空の名前
            [("A",)],            # 組の要素が足りない
            "A,1000",            # 一覧ではない
        ]
        for rows in bad_cases:
            with self.subTest(rows=rows):
                with self.assertRaises(ValueError):
                    donation_totals(rows)


if __name__ == "__main__":
    unittest.main()
