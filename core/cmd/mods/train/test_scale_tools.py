# scale_tools の試験（U2320）。縮尺による換算の値と丸め、印画紙への収まり（回転を含む）、不正な入力の拒否を確かめる。
# {"責務":{"test_scale_tools":"縮尺の換算と印画紙の収まりの判定、入力の拒否を確かめる"},
#  "処理":["図上の長さから実長を求める値と丸めを確かめる","実長から図上の長さを求める値と丸めを確かめる","印画紙への収まりを回転の有無で確かめる","負・ゼロ・n の範囲外・bool・非有限の入力を拒否することを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":{"ファイル":"なし"}}
import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scale_tools  # noqa: E402

# 試験で使う印画紙の辞書（表ではなく、試験の中で作る値）
PAPER_2L = {"width": 127, "height": 178, "name": "2L"}


class MapToRealTest(unittest.TestCase):
    # {"責務":{"MapToRealTest":"図上の長さから実長への換算を確かめる"},"処理":["基本の換算を確かめる","小数第3位の丸めを確かめる","表示文を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_basic_conversion(self):
        # 図上 25 mm を 1:500 にすると、実長は 12.5 m
        result = scale_tools.map_to_real(25, 500)
        self.assertEqual(result["meters"], Decimal("12.500"))
        self.assertIn("12.500 m", result["display"])

    def test_rounds_half_up_to_three_decimals(self):
        # 1.2345 mm × 1 ÷ 1000 × 1000 は 1.2345 m、第3位で五の切り上げ（1.235）
        result = scale_tools.map_to_real(1.2345, 1000)
        self.assertEqual(result["meters"], Decimal("1.235"))

    def test_ratio_one_is_same_length(self):
        # 1:1 は図上と実長が同じ（mm を m に直すだけ）
        result = scale_tools.map_to_real(500, 1)
        self.assertEqual(result["meters"], Decimal("0.500"))


class RealToMapTest(unittest.TestCase):
    # {"責務":{"RealToMapTest":"実長から図上の長さへの換算を確かめる"},"処理":["基本の換算を確かめる","小数第1位の丸めを確かめる","往復の一致を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_basic_conversion(self):
        # 実長 12.5 m を 1:500 にすると、図上は 25.0 mm
        self.assertEqual(scale_tools.real_to_map(12.5, 500), Decimal("25.0"))

    def test_rounds_half_up_to_one_decimal(self):
        # 1 m を 1:3000 にすると 0.3333… mm → 0.3 mm
        self.assertEqual(scale_tools.real_to_map(1, 3000), Decimal("0.3"))
        # 1.5 m を 1:1000 にすると 1.5 mm（ちょうど）
        self.assertEqual(scale_tools.real_to_map(1.5, 1000), Decimal("1.5"))

    def test_round_trip_matches_original(self):
        # 図上 → 実長 → 図上 で元の値に戻る（小数第1位の範囲で）
        meters = scale_tools.map_to_real(42.5, 250)["meters"]
        self.assertEqual(scale_tools.real_to_map(meters, 250), Decimal("42.5"))


class PaperFitTest(unittest.TestCase):
    # {"責務":{"PaperFitTest":"印画紙の寸法への収まりを確かめる"},"処理":["そのまま収まる場合を確かめる","回転して収まる場合を確かめる","収まらない場合と表示文を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_fits_without_rotation(self):
        # 89×127 mm は 127×178 mm の 2L に、そのまま収まる
        result = scale_tools.paper_fit(89, 127, PAPER_2L)
        self.assertTrue(result["fits"])
        self.assertEqual(result["paper"], "2L")
        self.assertIn("そのまま", result["display"])

    def test_fits_only_when_rotated(self):
        # 178×127 mm は、そのままでは 127 幅に入らないが、回転すれば収まる
        result = scale_tools.paper_fit(178, 127, PAPER_2L)
        self.assertTrue(result["fits"])
        self.assertIn("回転して", result["display"])

    def test_does_not_fit(self):
        # 200×150 mm はどちらの向きでも 2L に入らない
        result = scale_tools.paper_fit(200, 150, PAPER_2L)
        self.assertFalse(result["fits"])
        self.assertIn("収まりません", result["display"])

    def test_name_defaults_to_dimensions(self):
        # 名前が無い辞書は、寸法の文字を名前にする
        result = scale_tools.paper_fit(100, 100, {"width": 127, "height": 178})
        self.assertEqual(result["paper"], "127×178 mm")


class RejectionTest(unittest.TestCase):
    # {"責務":{"RejectionTest":"不正な入力の拒否を確かめる"},"処理":["負・ゼロを拒否する","n の範囲外を拒否する","bool・文字・非有限の数を拒否する","印画紙の辞書の不備を拒否する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_zero_and_negative_lengths_are_rejected(self):
        # 図上の長さ・実長が 0 以下なら拒否する
        with self.assertRaises(ValueError):
            scale_tools.map_to_real(0, 100)
        with self.assertRaises(ValueError):
            scale_tools.map_to_real(-1, 100)
        with self.assertRaises(ValueError):
            scale_tools.real_to_map(0, 100)
        with self.assertRaises(ValueError):
            scale_tools.real_to_map(-2.5, 100)

    def test_ratio_below_one_is_rejected(self):
        # n が 1 未満、0 以下の縮尺は拒否する
        with self.assertRaises(ValueError):
            scale_tools.map_to_real(10, 0.5)
        with self.assertRaises(ValueError):
            scale_tools.real_to_map(10, 0)
        with self.assertRaises(ValueError):
            scale_tools.real_to_map(10, -100)

    def test_bool_text_and_non_finite_are_rejected(self):
        # bool・文字列・NaN・無限大は数として扱わず拒否する
        with self.assertRaises(ValueError):
            scale_tools.map_to_real(True, 100)
        with self.assertRaises(ValueError):
            scale_tools.map_to_real("10", 100)
        with self.assertRaises(ValueError):
            scale_tools.map_to_real(float("nan"), 100)
        with self.assertRaises(ValueError):
            scale_tools.real_to_map(float("inf"), 100)
        with self.assertRaises(ValueError):
            scale_tools.real_to_map(10, False)

    def test_invalid_paper_and_photo_are_rejected(self):
        # 印画紙が辞書でない・キー不足、写真の寸法が負やゼロなら拒否する
        with self.assertRaises(ValueError):
            scale_tools.paper_fit(89, 127, [127, 178])
        with self.assertRaises(ValueError):
            scale_tools.paper_fit(89, 127, {"width": 127})
        with self.assertRaises(ValueError):
            scale_tools.paper_fit(0, 127, PAPER_2L)
        with self.assertRaises(ValueError):
            scale_tools.paper_fit(89, -127, PAPER_2L)
        with self.assertRaises(ValueError):
            scale_tools.paper_fit(89, 127, {"width": 127, "height": 0})


if __name__ == "__main__":
    unittest.main()
