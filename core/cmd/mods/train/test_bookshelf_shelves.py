# bookshelf_shelves（U5219）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"本棚の段数の計算、切り上げ、拒否する入力、表示の形を試験する"}}
import unittest

from bookshelf_shelves import bookshelf_shelves, bookshelf_shelves_text


class BookshelfShelvesTest(unittest.TestCase):
    # {"責務":{"BookshelfShelvesTest":"bookshelf_shelves と bookshelf_shelves_text の動作を試験する"}}

    # 試験名: 冊数に厚さを掛けた合計を段の高さで割り、切り上げる
    def test_rounds_up_total_thickness_over_height(self):
        # 30 冊 × 25 ミリメートル = 750 ミリメートル。段の高さ 300 で割ると 2.5 → 3 段
        self.assertEqual(bookshelf_shelves(30, 25, 300), 3)
        # ちょうど割り切れる時は切り上げても同じ値
        self.assertEqual(bookshelf_shelves(12, 25, 300), 1)

    # 試験名: 冊数が 0 の時は 0 段になる
    def test_zero_books_returns_zero(self):
        self.assertEqual(bookshelf_shelves(0, 25, 300), 0)

    # 試験名: 負の値や範囲外の入力は拒否する
    def test_rejects_negative_or_out_of_range(self):
        with self.assertRaises(ValueError):
            bookshelf_shelves(-1, 25, 300)
        with self.assertRaises(ValueError):
            bookshelf_shelves(10, 0, 300)
        with self.assertRaises(ValueError):
            bookshelf_shelves(10, 25, -300)

    # 試験名: 型が不正な入力は拒否する
    def test_rejects_wrong_type(self):
        with self.assertRaises(ValueError):
            bookshelf_shelves(10.5, 25, 300)
        with self.assertRaises(ValueError):
            bookshelf_shelves(10, "25", 300)
        with self.assertRaises(ValueError):
            bookshelf_shelves(True, 25, 300)
        with self.assertRaises(ValueError):
            bookshelf_shelves(10, 25, float("inf"))

    # 試験名: 結果の単位（段）と表示の形を確かめる
    def test_text_shows_shelf_unit(self):
        self.assertEqual(bookshelf_shelves_text(3), "3段")


if __name__ == "__main__":
    unittest.main()
