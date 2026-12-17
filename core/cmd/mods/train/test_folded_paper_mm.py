# folded_paper_mm（U5521）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"紙を折った回数と厚さから厚さを求める関数の計算結果、拒否する入力、結果の型と表示を試験する"}}
import unittest

from folded_paper_mm import folded_paper_mm


class FoldedPaperMmTest(unittest.TestCase):
    # {"責務":{"FoldedPaperMmTest":"folded_paper_mm の計算結果、拒否する入力、結果の型と表示を試験する"}}

    # 試験名: 代表的な値で 紙の厚さ × 2 の回数乗を小数第一位に四捨五入した値になる
    def test_representative_values(self):
        # 0 回折りは元の厚さのまま
        self.assertEqual(folded_paper_mm(0, 0.1)["値"], 0.1)
        # 1 回折ると 0.2 ミリメートル
        self.assertEqual(folded_paper_mm(1, 0.1)["値"], 0.2)
        # 10 回折ると 0.1 × 1024 = 102.4 ミリメートル
        self.assertEqual(folded_paper_mm(10, 0.1)["値"], 102.4)
        # 20 回折ると 0.1 × 1048576 = 104857.6 ミリメートル
        self.assertEqual(folded_paper_mm(20, 0.1)["値"], 104857.6)
        # 0.05 × 2 = 0.1（小数第一位で四捨五入すると 0.1、境界の 0.05 は切り上がる）
        self.assertEqual(folded_paper_mm(0, 0.05)["値"], 0.1)
        # 4 回折ると 0.01 × 16 = 0.16 なので 0.2
        self.assertEqual(folded_paper_mm(4, 0.01)["値"], 0.2)

    # 試験名: 負の値や範囲外の入力は ValueError にする
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            folded_paper_mm(-1, 0.1)
        with self.assertRaises(ValueError):
            folded_paper_mm(31, 0.1)
        with self.assertRaises(ValueError):
            folded_paper_mm(1, 0.009)
        with self.assertRaises(ValueError):
            folded_paper_mm(1, 1.01)
        # 回数は整数だけ受け付ける（小数と bool を拒否する）
        with self.assertRaises(ValueError):
            folded_paper_mm(1.5, 0.1)
        with self.assertRaises(ValueError):
            folded_paper_mm(True, 0.1)
        # 厚さは数値でなければ拒否する
        with self.assertRaises(ValueError):
            folded_paper_mm(1, "0.1")

    # 試験名: 結果の単位と表示の形を確かめる
    def test_unit_and_display(self):
        result = folded_paper_mm(10, 0.1)
        # 結果は辞書で、値は float、単位はミリメートル
        self.assertIsInstance(result, dict)
        self.assertIsInstance(result["値"], float)
        self.assertEqual(result["単位"], "ミリメートル")
        # 表示は小数第一位まで書いたミリメートル表記
        self.assertEqual(result["表示"], "102.4 ミリメートル")


if __name__ == "__main__":
    unittest.main()
