# donation_progress（U5315）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"寄付の達成率と残りの額の計算、拒否する入力、表示の形を試験する"}}
import unittest

from donation_progress import donation_progress, donation_progress_label


class DonationProgressTest(unittest.TestCase):
    # {"責務":{"DonationProgressTest":"donation_progress の計算結果と拒否する入力を試験する"}}

    # 試験名: 達成率は小数第一位に四捨五入され、残りは目標から集まった額を引いた値になる
    def test_rate_rounded_and_remaining(self):
        result = donation_progress(1000, 333)
        self.assertEqual(result["達成率"], 33.3)
        self.assertEqual(result["残り"], 667)
        # 1 ÷ 3 = 33.33… → 33.3
        self.assertEqual(donation_progress(3, 1)["達成率"], 33.3)

    # 試験名: 0.05 の端数は半数を上へ丸める（1 ÷ 16 = 6.25 → 6.3）
    def test_half_rounds_up(self):
        self.assertEqual(donation_progress(16, 1)["達成率"], 6.3)
        self.assertEqual(donation_progress(8, 1)["達成率"], 12.5)

    # 試験名: 目標を超えた時は 100％ を超えてもよく、残りは 0 になる
    def test_over_goal_has_no_upper_limit(self):
        result = donation_progress(1000, 2000)
        self.assertEqual(result["達成率"], 200.0)
        self.assertEqual(result["残り"], 0)

    # 試験名: 目標が 0 以下、集まった額が負、整数でない値は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            donation_progress(0, 0)
        with self.assertRaises(ValueError):
            donation_progress(1000, -1)
        with self.assertRaises(ValueError):
            donation_progress(1000.0, 100)
        with self.assertRaises(ValueError):
            donation_progress(1000, True)

    # 試験名: 表示は「達成率 N.N%・残り N円」の形になり、不正な辞書は ValueError
    def test_label_shows_rate_and_remaining(self):
        result = donation_progress(1000, 333)
        self.assertEqual(donation_progress_label(result), "達成率 33.3%・残り 667円")
        with self.assertRaises(ValueError):
            donation_progress_label({"達成率": 33.3})
        with self.assertRaises(ValueError):
            donation_progress_label({"達成率": 33.3, "残り": -1})
