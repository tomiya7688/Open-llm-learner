# 粉と水の割合の換算（U2314）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"割合の計算・総量からの換算・粉の欠落・負の量・0 の割合を確かめる"},
#  "処理":["ratios の割合と表示文を確かめる","ratios の丸め（ROUND_HALF_UP）を確かめる","ratios の不正な入力が ValueError になることを確かめる","scale_to_total の換算と合計の近さを確かめる","scale_to_total の粉の欠落・0 以下の割合・総量の不正を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest
from decimal import Decimal

import baker_ratio_tools as br


# {"責務":{"BakerRatioToolsTest":"baker_ratio_tools の割合の算出・総量からの換算・検査を確かめる unittest の試験群"}}
class BakerRatioToolsTest(unittest.TestCase):

    # {"責務":{"test_ratios_basic_percentages":"粉を 100％ とした割合と表示文が正しいことを確かめる"}}
    def test_ratios_basic_percentages(self):
        r = br.ratios(500, [{"name": "水", "grams": 350}, {"name": "塩", "grams": 10}])
        self.assertEqual(r["flour_percent"], 100)
        self.assertEqual(r["items"], [
            {"name": "水", "percent": Decimal("70.0")},
            {"name": "塩", "percent": Decimal("2.0")},
        ])
        self.assertEqual(r["display"], "粉 100％、水 70.0％、塩 2.0％")

    # {"責務":{"test_ratios_rounds_to_one_decimal":"割合が小数第1位まで四捨五入されることを確かめる"}}
    def test_ratios_rounds_to_one_decimal(self):
        r = br.ratios(300, [{"name": "水", "grams": 100}])
        # 33.333... は 33.3 になる
        self.assertEqual(r["items"][0]["percent"], Decimal("33.3"))

    # {"責務":{"test_ratios_half_up_rounding":"0.25 が ROUND_HALF_UP で 0.3 になることを確かめる"}}
    def test_ratios_half_up_rounding(self):
        r = br.ratios(400, [{"name": "砂糖", "grams": 1}])
        # 0.25 は切り上げて 0.3 になる（銀行丸めなら 0.2）
        self.assertEqual(r["items"][0]["percent"], Decimal("0.3"))

    # {"責務":{"test_ratios_rejects_non_positive_flour":"粉の量が 0 以下で ValueError になることを確かめる"}}
    def test_ratios_rejects_non_positive_flour(self):
        with self.assertRaises(ValueError):
            br.ratios(0, [{"name": "水", "grams": 10}])
        with self.assertRaises(ValueError):
            br.ratios(-1, [{"name": "水", "grams": 10}])

    # {"責務":{"test_ratios_rejects_negative_ingredient":"材料の量が負で ValueError になることを確かめる"}}
    def test_ratios_rejects_negative_ingredient(self):
        with self.assertRaises(ValueError):
            br.ratios(500, [{"name": "水", "grams": -5}])

    # {"責務":{"test_ratios_rejects_bad_values":"bool・文字・空の材料名などの不正な値が ValueError になることを確かめる"}}
    def test_ratios_rejects_bad_values(self):
        with self.assertRaises(ValueError):
            br.ratios(True, [{"name": "水", "grams": 10}])
        with self.assertRaises(ValueError):
            br.ratios(500, [{"name": "水", "grams": "多い"}])
        with self.assertRaises(ValueError):
            br.ratios(500, [{"name": "  ", "grams": 10}])
        with self.assertRaises(ValueError):
            br.ratios(500, ["水"])

    # {"責務":{"test_scale_to_total_known_values":"割合から総量に合わせた量が正しいことを確かめる"}}
    def test_scale_to_total_known_values(self):
        out = br.scale_to_total({"粉": 100, "水": 70, "塩": 2}, 1000)
        self.assertEqual(out["粉"], Decimal("581.4"))
        self.assertEqual(out["水"], Decimal("407.0"))
        self.assertEqual(out["塩"], Decimal("11.6"))

    # {"責務":{"test_scale_to_total_sum_is_close_to_total":"換算後の合計が総量に近いことを確かめる"}}
    def test_scale_to_total_sum_is_close_to_total(self):
        cases = [
            ({"粉": 100, "水": 65}, 900),
            ({"粉": 100, "水": 70, "塩": 2, "酵母": 1}, 2500),
            ({"粉": 100, "水": 80, "油": 5, "砂糖": 12}, 333),
        ]
        for percents, total in cases:
            out = br.scale_to_total(percents, total)
            s = sum(out.values(), Decimal("0"))
            # 各材料は小数第1位で丸めるので、誤差は材料数の半分の 0.1 までに収まる
            self.assertLessEqual(abs(s - Decimal(total)), Decimal("0.1") * len(percents) / 2)

    # {"責務":{"test_scale_to_total_requires_flour":"粉が無いと ValueError になることを確かめる"}}
    def test_scale_to_total_requires_flour(self):
        with self.assertRaises(ValueError):
            br.scale_to_total({"水": 70, "塩": 2}, 1000)

    # {"責務":{"test_scale_to_total_rejects_zero_or_negative_percent":"割合が 0 以下で ValueError になることを確かめる"}}
    def test_scale_to_total_rejects_zero_or_negative_percent(self):
        with self.assertRaises(ValueError):
            br.scale_to_total({"粉": 100, "水": 0}, 1000)
        with self.assertRaises(ValueError):
            br.scale_to_total({"粉": 100, "水": -70}, 1000)

    # {"責務":{"test_scale_to_total_rejects_non_positive_total":"総量が 0 以下や数でない値で ValueError になることを確かめる"}}
    def test_scale_to_total_rejects_non_positive_total(self):
        with self.assertRaises(ValueError):
            br.scale_to_total({"粉": 100, "水": 70}, 0)
        with self.assertRaises(ValueError):
            br.scale_to_total({"粉": 100, "水": 70}, -500)
        with self.assertRaises(ValueError):
            br.scale_to_total({"粉": 100, "水": 70}, "千")


if __name__ == "__main__":
    unittest.main()
