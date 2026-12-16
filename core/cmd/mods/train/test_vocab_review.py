# vocab_review（U4714）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"単語の次の復習日の計算と拒否する入力を試験する"}}
import unittest

from vocab_review import next_review_date


class NextReviewDateTest(unittest.TestCase):
    # {"責務":{"NextReviewDateTest":"next_review_date の計算結果と拒否する入力を試験する"}}

    # 正答なら段階を一つ進め、段階の日数を覚えた日に足す
    def test_correct_moves_to_next_stage(self):
        result = next_review_date("2026-12-16", True)
        self.assertEqual(result, {"次の段階": 1, "復習日": "2026-12-19"})

    # 誤答なら段階を 0 に戻し、翌日に復習する
    def test_wrong_resets_to_first_stage(self):
        result = next_review_date("2026-12-16", False, stage=4)
        self.assertEqual(result, {"次の段階": 0, "復習日": "2026-12-17"})

    # 最後の段階で正答しても段階は据え置き、60 日後に復習する
    def test_last_stage_stays_at_last(self):
        result = next_review_date("2026-12-16", True, stage=5)
        self.assertEqual(result, {"次の段階": 5, "復習日": "2027-02-14"})

    # 日付の形式が不正、存在しない日付、正答が真偽値でない時は拒否する
    def test_rejects_bad_date_or_flag(self):
        with self.assertRaises(ValueError):
            next_review_date("2026/12/16", True)
        with self.assertRaises(ValueError):
            next_review_date("2026-02-30", True)
        with self.assertRaises(ValueError):
            next_review_date("2026-12-16", "yes")

    # 段階が範囲外、または整数でない時は拒否する
    def test_rejects_bad_stage(self):
        with self.assertRaises(ValueError):
            next_review_date("2026-12-16", True, stage=6)
        with self.assertRaises(ValueError):
            next_review_date("2026-12-16", True, stage=-1)
        with self.assertRaises(ValueError):
            next_review_date("2026-12-16", True, stage=True)


if __name__ == "__main__":
    unittest.main()
