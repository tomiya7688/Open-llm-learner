# 活字の級数の換算（U2316）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"級・mm・ポイントの換算、往復、丸め（ROUND_HALF_UP）、負・ゼロ・不正値の拒否、定数を確かめる"},
#  "処理":["級と mm の往復を確かめる","級とポイントの往復を確かめる","小数第2位の丸め（ROUND_HALF_UP）を確かめる","定数（1 級 = 0.25 mm、1 ポイント = 0.352778 mm）を確かめる","負・ゼロの ValueError を確かめる","bool・文字・inf・nan の ValueError を確かめる","表示文を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest
from decimal import Decimal

import type_size_tools as ts


# {"責務":{"TypeSizeToolsTest":"type_size_tools の級・mm・ポイントの換算と検査を確かめる unittest の試験群"}}
class TypeSizeToolsTest(unittest.TestCase):

    # {"責務":{"test_kyu_mm_round_trip":"級から mm へ、mm から級へ戻しても同じ級数になることを確かめる"}}
    def test_kyu_mm_round_trip(self):
        for kyu in [1, 5, 10, 12, 20]:
            with self.subTest(kyu=kyu):
                mm = ts.kyu_to_mm(kyu)["mm"]
                back = ts.mm_to_kyu(mm)["kyu"]
                self.assertEqual(back, Decimal(kyu).quantize(Decimal("0.01")))

    # {"責務":{"test_kyu_point_round_trip":"級からポイントへ、ポイントから級へ戻すと誤差が 0.01 級以内になることを確かめる"}}
    def test_kyu_point_round_trip(self):
        # 小数第2位で丸めるため、往復の誤差は 0.01 級の範囲に収まる
        for kyu in [1, 2, 10, 20]:
            with self.subTest(kyu=kyu):
                point = ts.kyu_to_point(kyu)["point"]
                back = ts.point_to_kyu(point)["kyu"]
                self.assertLessEqual(abs(back - Decimal(kyu)), Decimal("0.01"))

    # {"責務":{"test_known_values":"既知の換算の値（10 級 = 2.50 mm、10 級 = 7.09 ポイント）を確かめる"}}
    def test_known_values(self):
        self.assertEqual(ts.kyu_to_mm(10)["mm"], Decimal("2.50"))
        self.assertEqual(ts.mm_to_kyu(2.5)["kyu"], Decimal("10.00"))
        self.assertEqual(ts.kyu_to_point(10)["point"], Decimal("7.09"))
        self.assertEqual(ts.point_to_kyu(7.09)["kyu"], Decimal("10.00"))

    # {"責務":{"test_half_up_rounding":"小数第2位の丸めが ROUND_HALF_UP（五を切り上げ）であることを確かめる"}}
    def test_half_up_rounding(self):
        # 0.1 級 = 0.025 mm。五を切り上げて 0.03 mm になる（HALF_EVEN なら 0.02）
        self.assertEqual(ts.kyu_to_mm(Decimal("0.1"))["mm"], Decimal("0.03"))
        # 0.00625 mm = 0.025 級。五を切り上げて 0.03 級になる
        self.assertEqual(ts.mm_to_kyu("0.00625")["kyu"], Decimal("0.03"))

    # {"責務":{"test_constants":"1 級 = 0.25 mm と 1 ポイント = 0.352778 mm の定数と、1/72 インチとの近さを確かめる"}}
    def test_constants(self):
        self.assertEqual(ts.KYU_MM, Decimal("0.25"))
        self.assertEqual(ts.POINT_MM, Decimal("0.352778"))
        # 1/72 インチ（25.4 mm ÷ 72）との差は、72 ポイント分でも 0.0001 mm 未満
        self.assertLess(abs(ts.POINT_MM * 72 - Decimal("25.4")), Decimal("0.0001"))

    # {"責務":{"test_zero_and_negative_rejected":"ゼロと負の値が全ての換算で ValueError になることを確かめる"}}
    def test_zero_and_negative_rejected(self):
        funcs = [ts.kyu_to_mm, ts.mm_to_kyu, ts.kyu_to_point, ts.point_to_kyu]
        for fn in funcs:
            for value in [0, -1, -0.5, "-2"]:
                with self.subTest(fn=fn.__name__, value=value):
                    with self.assertRaises(ValueError):
                        fn(value)

    # {"責務":{"test_invalid_values_rejected":"bool・文字・inf・nan・None が ValueError になることを確かめる"}}
    def test_invalid_values_rejected(self):
        for value in [True, "abc", float("inf"), float("nan"), None, [1]]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    ts.kyu_to_mm(value)
                with self.assertRaises(ValueError):
                    ts.point_to_kyu(value)

    # {"責務":{"test_display_text":"各関数の表示文が「値 単位 = 値 単位」の形式になることを確かめる"}}
    def test_display_text(self):
        self.assertEqual(ts.kyu_to_mm(10)["display"], "10級 = 2.50 mm")
        self.assertEqual(ts.mm_to_kyu("2.5")["display"], "2.5 mm = 10.00級")
        self.assertEqual(ts.kyu_to_point(10)["display"], "10級 = 7.09 ポイント")
        self.assertEqual(ts.point_to_kyu("7.09")["display"], "7.09 ポイント = 10.00級")


if __name__ == "__main__":
    unittest.main()
