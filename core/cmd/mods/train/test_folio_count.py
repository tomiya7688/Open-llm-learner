# folio_count（U4810）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"折り丁の数の切り上げ、余りのページ、拒否する入力を試験する"}}
import unittest

from folio_count import folio_count


class FolioCountTest(unittest.TestCase):
    # {"責務":{"FolioCountTest":"folio_count の計算結果と拒否する入力を試験する"}}

    # 試験名: ページ数を一折りで割り、切り上げで折り丁の数を返す
    def test_rounds_up_sheets(self):
        # 33 ページを 8 ページ一折りにすると 4.125 で、折り丁は 5
        self.assertEqual(folio_count(33, 8)["折り丁の数"], 5)
        # 32 ページは 8 ページ一折りで 4 折り丁ちょうど
        self.assertEqual(folio_count(32, 8)["折り丁の数"], 4)

    # 試験名: 余りのページを別に返す
    def test_returns_remainder_pages(self):
        self.assertEqual(folio_count(33, 8), {"折り丁の数": 5, "余りのページ": 1})
        self.assertEqual(folio_count(32, 8), {"折り丁の数": 4, "余りのページ": 0})

    # 試験名: ページ数 0 は折り丁 0、余り 0 を返す
    def test_zero_pages(self):
        self.assertEqual(folio_count(0, 16), {"折り丁の数": 0, "余りのページ": 0})

    # 試験名: 一折りのページ数が 4 の倍数でなければ拒否する
    def test_rejects_per_folio_not_multiple_of_four(self):
        with self.assertRaises(ValueError):
            folio_count(10, 6)
        with self.assertRaises(ValueError):
            folio_count(10, 0)

    # 試験名: ページ数が負、小数、または bool なら拒否する
    def test_rejects_bad_pages(self):
        with self.assertRaises(ValueError):
            folio_count(-1, 8)
        with self.assertRaises(ValueError):
            folio_count(8.0, 8)
        with self.assertRaises(ValueError):
            folio_count(True, 8)
