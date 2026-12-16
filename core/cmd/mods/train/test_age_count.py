# age_count（U4401）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"満年齢と数え年の計算、日付の検査、基準日の検査を試験する"}}
import unittest

from age_count import age_kazoe


class AgeKazoeTest(unittest.TestCase):
    # {"責務":{"AgeKazoeTest":"age_kazoe の計算結果と拒否する入力を試験する"}}

    # 試験名: 誕生日の前後で満年齢が一つ変わる
    def test_birthday_changes_full_age_by_one(self):
        # 誕生日の前日は一つ少なく、誕生日当日は一つ増える
        before = age_kazoe("2000-05-10", "2026-05-09")
        on_day = age_kazoe("2000-05-10", "2026-05-10")
        self.assertEqual(before["満年齢"], 25)
        self.assertEqual(on_day["満年齢"], 26)

    # 数え年は年が変わるごとに増え、誕生日には左右されない
    def test_kazoe_increases_with_new_year(self):
        before_new_year = age_kazoe("2000-05-10", "2026-12-31")
        after_new_year = age_kazoe("2000-05-10", "2027-01-01")
        self.assertEqual(before_new_year["数え年"], 27)
        self.assertEqual(after_new_year["数え年"], 28)
        self.assertEqual(after_new_year["満年齢"], 26)

    # 生まれた日と基準日が同じなら、満年齢は 0、数え年は 1
    def test_same_day_is_zero_and_one(self):
        result = age_kazoe("2026-12-16", "2026-12-16")
        self.assertEqual(result, {"満年齢": 0, "数え年": 1})

    # 基準日が生年月日より前の時は拒否する
    def test_rejects_today_before_birth(self):
        with self.assertRaises(ValueError):
            age_kazoe("2026-12-17", "2026-12-16")

    # 日付の形式が不正、または存在しない日付は拒否する
    def test_rejects_bad_date_format(self):
        with self.assertRaises(ValueError):
            age_kazoe("2000/05/10", "2026-05-10")
        with self.assertRaises(ValueError):
            age_kazoe("2000-02-30", "2026-05-10")
        with self.assertRaises(ValueError):
            age_kazoe(20000510, "2026-05-10")


if __name__ == "__main__":
    unittest.main()
