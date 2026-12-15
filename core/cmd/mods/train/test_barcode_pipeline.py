#!/usr/bin/env python3
# 画像から EAN-13 行の読み取りの結合試験（U3509）: barcode_scan の切り出しと barcode_read の読み取りが一連でつながることを確かめる。
# {"責務":{"BarcodePipelineTest":"輝度の二次元配列から scan_rows で 0/1 の列を切り出し、read_ean13 で 13 桁を読み戻せることを確かめる"},
#  "処理":["試験内で EAN-13 の輝度の画像を作る（黒が 0、白が 255）","scan_rows で切り出し、read_ean13 で読み取る","番号が一致することを確かめる","白い画像は読めない（ok が false）ことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},
#  "補足":["barcode_scan.py が無い時は、この試験の全体を unittest.skip で飛ばす（別の作業者が作成中）","scan_rows の戻り値（ok・bits の欄）は barcode_scan.py の実装に合わせた。一モジュールを一画素として画像を作る"]}
import importlib.util
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import barcode_read  # noqa: E402
import test_barcode_read  # noqa: E402

# barcode_scan.py が有るかを、読み込まずに確かめる（無い時は試験を skip する）
_HAS_SCAN = importlib.util.find_spec("barcode_scan") is not None
if _HAS_SCAN:
    import barcode_scan  # noqa: E402

# 画像を作る時の寸法（一つのモジュールの画素数、バーの行数、左右と上下の余白）。
# scan_rows は一モジュールを一画素として扱うため、画素数は 1 にする
_MODULE_PX = 1
_BAR_ROWS = 12
_MARGIN_PX = 10
_MARGIN_ROWS = 3


# {"責務":{"_make_gray":"0 と 1 の列（黒が 1）から、白い余白の付いた輝度の二次元配列を作る"},
#  "処理":["列の各要素を、モジュールの画素数だけ並べる（黒は 0、白は 255）","左右の余白を付ける","バーの行と上下の余白行を作る"],
#  "引数":{"bits":"0 と 1 の列（黒が 1）"},
#  "戻り値":{"型":"list","値":"輝度の二次元配列（行の列）"},
#  "副作用":{},"エラー":{}}
def _make_gray(bits):
    bar = [255] * _MARGIN_PX
    for b in bits:
        bar += [0 if b else 255] * _MODULE_PX
    bar += [255] * _MARGIN_PX
    width = len(bar)
    blank = [255] * width
    rows = [list(blank) for _ in range(_MARGIN_ROWS)]
    rows += [list(bar) for _ in range(_BAR_ROWS)]
    rows += [list(blank) for _ in range(_MARGIN_ROWS)]
    return rows


@unittest.skipUnless(_HAS_SCAN, "barcode_scan.py が無いため結合試験を飛ばす（別の作業者が作成中）")
class BarcodePipelineTest(unittest.TestCase):
    # {"責務":{"test_scan_then_read_round_trip":"画像から切り出して読んだ番号が、元の EAN-13 と一致することを確かめる"},"処理":["4006381333931 を EAN-13 の列にして画像にする","scan_rows で切り出し、ok が true であることを確かめる","read_ean13 で読み、番号が一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_scan_then_read_round_trip(self):
        code = "4006381333931"
        gray = _make_gray(test_barcode_read.encode_ean13(code))
        scanned = barcode_scan.scan_rows(gray)
        self.assertTrue(scanned["ok"])
        self.assertEqual(barcode_read.read_ean13(scanned["bits"]), {"ok": True, "code": code})

    # {"責務":{"test_blank_image_is_not_read":"バーの無い白い画像では読み取りが成功しないことを確かめる（境界）"},"処理":["白い画像を作る","scan_rows の ok が false であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_blank_image_is_not_read(self):
        gray = [[255] * 60 for _ in range(30)]
        scanned = barcode_scan.scan_rows(gray)
        self.assertFalse(scanned["ok"])


if __name__ == "__main__":
    unittest.main()
