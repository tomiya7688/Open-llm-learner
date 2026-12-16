# V4131 文書分割（重なり付き）の境界（重なりが長さ以上の時）の試験。外部通信はしない。
import unittest

import chunking as ch


# {"責務":{"ChunksBoundaryTest":"文書分割で重なりが上限以上の時に拒否し、上限未満の時は区間の長さが上限以下に収まることを確かめる"}}
class ChunksBoundaryTest(unittest.TestCase):
    # {"責務":{"test_overlap_equal_to_max_rejected":"重なりが区間の上限ちょうどの時は ValueError になることを確かめる"},
    #  "処理":["max_chars 3 に対して overlap 3 を渡し、ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_overlap_equal_to_max_rejected(self):
        with self.assertRaises(ValueError):
            ch.split_chunks("あいうえおかきく", 3, 3)

    # {"責務":{"test_overlap_greater_than_max_rejected":"重なりが区間の上限を超える時も ValueError になることを確かめる"},
    #  "処理":["max_chars 3 に対して overlap 4 を渡し、ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_overlap_greater_than_max_rejected(self):
        with self.assertRaises(ValueError):
            ch.split_chunks("あいうえおかきく", 3, 4)

    # {"責務":{"test_overlap_one_less_than_max_splits":"重なりが上限の一つ少ない時は受理し、各区間が上限以下で隣と重なることを確かめる"},
    #  "処理":["max_chars 3・overlap 2 で 8 字を分け、区間の列と先頭の重なりを確かめる"],"引数":{},"戻り値":[]}
    def test_overlap_one_less_than_max_splits(self):
        got = ch.split_chunks("あいうえおかきく", 3, 2)
        self.assertEqual(got, ["あいう", "いうえ", "うえお", "えおか", "おかき", "かきく"])
        for chunk in got:
            self.assertLessEqual(len(chunk), 3)

    # {"責務":{"test_overlap_invalid_types_rejected":"重なりが bool・負の数・整数でない時は ValueError になることを確かめる"},
    #  "処理":["overlap に True、-1、1.5 を渡して拒否されることを確かめる"],"引数":{},"戻り値":[]}
    def test_overlap_invalid_types_rejected(self):
        for bad in (True, -1, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    ch.split_chunks("あいうえおかきく", 3, bad)

    # {"責務":{"test_empty_text_gives_no_chunks":"空文字は区間 0 個になり、重なりの検査は通ることを確かめる"},
    #  "処理":["空文字を max_chars 3・overlap 2 で分けて空の列になることを確かめる"],"引数":{},"戻り値":[]}
    def test_empty_text_gives_no_chunks(self):
        self.assertEqual(ch.split_chunks("", 3, 2), [])


if __name__ == "__main__":
    unittest.main()
