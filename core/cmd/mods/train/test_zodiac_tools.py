# zodiac_tools（U4601）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"西暦の年から干支と十二支の番号を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from zodiac_tools import zodiac_of_year


class ZodiacOfYearTest(unittest.TestCase):
    # {"責務":{"ZodiacOfYearTest":"zodiac_of_year の計算結果と拒否する入力を試験する"}}

    # 試験名: 西暦 1984 年を甲子とし、六十年で一周する
    def test_cycle_of_sixty_years(self):
        self.assertEqual(zodiac_of_year(1984), {"干支": "甲子", "十二支番号": 1})
        self.assertEqual(zodiac_of_year(1985), {"干支": "乙丑", "十二支番号": 2})
        self.assertEqual(zodiac_of_year(2044), {"干支": "甲子", "十二支番号": 1})

    # 西暦 1 年は辛酉（十二支の番号 10）
    def test_year_one(self):
        self.assertEqual(zodiac_of_year(1), {"干支": "辛酉", "十二支番号": 10})

    # 年が 1 未満、整数でない、bool の時は ValueError
    def test_rejects_invalid_year(self):
        with self.assertRaises(ValueError):
            zodiac_of_year(0)
        with self.assertRaises(ValueError):
            zodiac_of_year(-5)
        with self.assertRaises(ValueError):
            zodiac_of_year(1984.0)
        with self.assertRaises(ValueError):
            zodiac_of_year(True)


if __name__ == "__main__":
    unittest.main()
