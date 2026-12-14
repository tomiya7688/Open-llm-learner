# 音量の数値の説明（U2309）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"帯の境界・範囲外・表の不正・差の符号を確かめる"},
#  "処理":["帯の境界（db 以下）を確かめる","範囲外が最後の帯になることを確かめる","空の表・昇順違い・label 空が ValueError になることを確かめる","差の符号と表示文を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest
from decimal import Decimal

import sound_level_tools as sl

# 試験で使う帯の表（max_db の昇順）
BANDS = [
    {"max_db": 30, "label": "静か"},
    {"max_db": 60, "label": "普通"},
    {"max_db": 90, "label": "うるさい"},
]


# {"責務":{"SoundLevelToolsTest":"sound_level_tools の帯の判定・表の検査・差の符号を検査する unittest の試験群"}}
class SoundLevelToolsTest(unittest.TestCase):

    # {"責務":{"test_band_boundary_inclusive":"max_db の値ちょうどがその帯に含まれることを確かめる"}}
    def test_band_boundary_inclusive(self):
        self.assertEqual(sl.describe_level(30, BANDS)["label"], "静か")
        self.assertEqual(sl.describe_level(60, BANDS)["label"], "普通")

    # {"責務":{"test_band_just_above_boundary":"境界をわずかに超えた値が次の帯に入ることを確かめる"}}
    def test_band_just_above_boundary(self):
        self.assertEqual(sl.describe_level("30.1", BANDS)["label"], "普通")
        self.assertEqual(sl.describe_level(Decimal("60.01"), BANDS)["label"], "うるさい")

    # {"責務":{"test_out_of_range_uses_last_band":"最後の max_db を超える値が最後の帯として扱われることを確かめる"}}
    def test_out_of_range_uses_last_band(self):
        r = sl.describe_level(120, BANDS)
        self.assertEqual(r["label"], "うるさい")
        self.assertEqual(r["display"], "120 dB: うるさい")

    # {"責務":{"test_below_first_band":"最小の帯より小さい負の値が最初の帯に入ることを確かめる"}}
    def test_below_first_band(self):
        self.assertEqual(sl.describe_level(-10, BANDS)["label"], "静か")

    # {"責務":{"test_display_and_db_result":"戻り値の db と display の形式を確かめる"}}
    def test_display_and_db_result(self):
        r = sl.describe_level(45.5, BANDS)
        self.assertEqual(r["db"], Decimal("45.5"))
        self.assertEqual(r["label"], "普通")
        self.assertEqual(r["display"], "45.5 dB: 普通")
        self.assertEqual(set(r.keys()), {"db", "label", "display"})

    # {"責務":{"test_empty_bands_rejected":"空の表が ValueError になることを確かめる"}}
    def test_empty_bands_rejected(self):
        with self.assertRaises(ValueError):
            sl.describe_level(10, [])
        with self.assertRaises(ValueError):
            sl.describe_level(10, ())

    # {"責務":{"test_unsorted_bands_rejected":"max_db が昇順でない表・同じ値が続く表が ValueError になることを確かめる"}}
    def test_unsorted_bands_rejected(self):
        unsorted = [{"max_db": 60, "label": "普通"}, {"max_db": 30, "label": "静か"}]
        with self.assertRaises(ValueError):
            sl.describe_level(10, unsorted)
        # 同じ値が続く表も、厳密な昇順でないので拒否する
        duplicated = [{"max_db": 30, "label": "静か"}, {"max_db": 30, "label": "別"}]
        with self.assertRaises(ValueError):
            sl.describe_level(10, duplicated)

    # {"責務":{"test_empty_label_rejected":"label が空・空白だけの帯が ValueError になることを確かめる"}}
    def test_empty_label_rejected(self):
        with self.assertRaises(ValueError):
            sl.describe_level(10, [{"max_db": 30, "label": ""}])
        with self.assertRaises(ValueError):
            sl.describe_level(10, [{"max_db": 30, "label": "  "}])

    # {"責務":{"test_invalid_db_rejected":"bool・文字・nan・inf の値が ValueError になることを確かめる"}}
    def test_invalid_db_rejected(self):
        with self.assertRaises(ValueError):
            sl.describe_level(True, BANDS)
        with self.assertRaises(ValueError):
            sl.describe_level("abc", BANDS)
        with self.assertRaises(ValueError):
            sl.describe_level(float("nan"), BANDS)
        with self.assertRaises(ValueError):
            sl.describe_level(float("inf"), BANDS)

    # {"責務":{"test_compare_sign":"差は a - b で、符号が大小関係どおりになることを確かめる"}}
    def test_compare_sign(self):
        r = sl.compare_levels(70, 40, BANDS)
        self.assertEqual(r["diff_db"], Decimal("30"))
        self.assertEqual(r["a"]["label"], "うるさい")
        self.assertEqual(r["b"]["label"], "普通")
        r = sl.compare_levels(20, 50, BANDS)
        self.assertEqual(r["diff_db"], Decimal("-30"))
        self.assertEqual(r["a"]["display"], "20 dB: 静か")

    # {"責務":{"test_compare_same_value_zero":"同じ値の比較で差が 0 になることを確かめる"}}
    def test_compare_same_value_zero(self):
        r = sl.compare_levels(50, 50.0, BANDS)
        self.assertEqual(r["diff_db"], Decimal("0"))

    # {"責務":{"test_compare_rejects_invalid_bands":"比較でも表の不正が ValueError になることを確かめる"}}
    def test_compare_rejects_invalid_bands(self):
        with self.assertRaises(ValueError):
            sl.compare_levels(10, 20, [])


if __name__ == "__main__":
    unittest.main()
