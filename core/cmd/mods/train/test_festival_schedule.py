# 祭礼の日程表（U4218）の試験。festival_schedule.festival_days の並び順・曜日と不正入力の拒否を確かめる。
# 外部接続は使わない。
# {"責務":{"module":"festival_days の日付順・曜日と ValueError による拒否を試験する"},
#  "処理":["日付順に並べ、曜日を付けることを確かめる","不正な年・行事・実在しない日を ValueError で拒否することを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

from festival_schedule import festival_days


# {"責務":{"FestivalDaysTest":"祭礼の日程表の正常系と不正入力を試験する"},
#  "フィールド":{},
#  "処理":["日付順に並べ、曜日を付ける","同じ日の行事は入力順を保つ","不正な入力を ValueError にする"]}
class FestivalDaysTest(unittest.TestCase):
    # 日付順に並べ、曜日を付ける
    def test_日付順に並べ_曜日を付ける(self):
        events = [(8, 15, "夏祭り"), (7, 1, "山開き")]
        result = festival_days(2026, events)
        self.assertEqual(
            result,
            [
                {"date": "2026-07-01", "weekday": "水", "name": "山開き"},
                {"date": "2026-08-15", "weekday": "土", "name": "夏祭り"},
            ],
        )

    # 同じ日の行事は入力の順を保つ
    def test_同じ日は入力の順を保つ(self):
        events = [(1, 1, "甲"), (1, 1, "乙")]
        result = festival_days(2027, events)
        self.assertEqual([r["name"] for r in result], ["甲", "乙"])

    # 空の一覧は空の日程表を返す
    def test_空の一覧は空を返す(self):
        self.assertEqual(festival_days(2026, []), [])

    # 不正な年を ValueError で拒否する
    def test_不正な年を拒否する(self):
        for bad in [0, 10000, True, "2026"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    festival_days(bad, [])

    # 実在しない日や不正な行事を ValueError で拒否する
    def test_不正な行事を拒否する(self):
        with self.assertRaises(ValueError):
            festival_days(2026, [(2, 30, "祭")])
        with self.assertRaises(ValueError):
            festival_days(2026, [(13, 1, "祭")])
        with self.assertRaises(ValueError):
            festival_days(2026, [(1, 1, "")])
        with self.assertRaises(ValueError):
            festival_days(2026, [(1, 1)])


if __name__ == "__main__":
    unittest.main()
