# exif_strip の試験。GPS を含む最小の JPEG を組み立て、位置の値が消えること、JPEG でない入力と切れたデータの拒否を確かめる（U1906）。
# {"責務":{"test_exif_strip":"strip_gps の振る舞い（GPS の除去、長さの保持、不正入力の拒否）を unittest で確かめる"},
#  "処理":["テスト内で Exif の GPS を含む最小の JPEG を組み立てる","処理後に緯度・経度の値と GPS の IFD ポインタが残らないことを確かめる","JPEG でない入力・切れたデータ・壊れた Exif を ValueError にすることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（メモリ上のバイト列だけを使う）"}}
import struct
import unittest

import exif_strip

# TIFF の先頭（JPEG の先頭から数えて SOI 2・APP1 マーカー 2・長さ 2・Exif 識別子 6 バイト）
TIFF_BASE = 12

# IFD0 の GPS ポインタの値の位置（TIFF の先頭から 30 バイト目、絶対位置 TIFF_BASE + 18）
GPS_POINTER_POS = TIFF_BASE + 18

# 緯度と経度の有理数（分子・分母の組）。位置の値として試験で探す
LAT_RATIONALS = [(35, 1), (41, 1), (3000, 100)]
LON_RATIONALS = [(139, 1), (41, 1), (2000, 100)]


# {"責務":{"_fmt":"バイト順の接頭辞と書式の文字を連結して struct の書式を作る"},"引数":{"order":"< か >","letter":"struct の書式の文字列"},"戻り値":"struct の書式",
#  "エラー":"なし","副作用":{"ファイル":"なし"}}
def _fmt(order, letter):
    return order + letter


# {"責務":{"_rationals":"有理数の列をバイト列にする"},"引数":{"values":"(分子, 分母) の列","order":"バイト順の書式"},
#  "戻り値":"バイト列","エラー":"なし","副作用":{"ファイル":"なし"}}
def _rationals(values, order):
    out = b""
    for num, den in values:
        out += struct.pack(_fmt(order, "II"), num, den)
    return out


# {"責務":{"_build_jpeg":"GPS を含む（または含まない）最小の JPEG を組み立てる"},
#  "引数":{"gps":"True なら GPS の IFD を持つ","order":"Exif のバイト順（< か >）"},
#  "戻り値":"JPEG のバイト列","エラー":"なし","副作用":{"ファイル":"なし"}}
def _build_jpeg(gps=True, order="<"):
    # 位置の値（緯度と経度）は GPS の IFD の後ろに置く
    lat_bytes = _rationals(LAT_RATIONALS, order)
    lon_bytes = _rationals(LON_RATIONALS, order)
    header = b"II" if order == "<" else b"MM"
    tiff = header + struct.pack(_fmt(order, "H"), 42) + struct.pack(_fmt(order, "I"), 8)
    if gps:
        # IFD0 は 1 件（GPS の IFD へのポインタ）。GPS の IFD は 26 バイト目から始まる
        gps_ifd_pos = 8 + 2 + 12 + 4
        tiff += struct.pack(_fmt(order, "H"), 1)
        tiff += struct.pack(_fmt(order, "HHI"), 0x8825, 4, 1) + struct.pack(_fmt(order, "I"), gps_ifd_pos)
        tiff += struct.pack(_fmt(order, "I"), 0)
        # GPS の IFD は緯度の参照（N）・緯度・経度の 3 件
        lat_pos = gps_ifd_pos + 2 + 12 * 3 + 4
        lon_pos = lat_pos + len(lat_bytes)
        tiff += struct.pack(_fmt(order, "H"), 3)
        tiff += struct.pack(_fmt(order, "HHI"), 1, 2, 2) + b"N\x00\x00\x00"
        tiff += struct.pack(_fmt(order, "HHI"), 2, 5, 3) + struct.pack(_fmt(order, "I"), lat_pos)
        tiff += struct.pack(_fmt(order, "HHI"), 4, 5, 3) + struct.pack(_fmt(order, "I"), lon_pos)
        tiff += struct.pack(_fmt(order, "I"), 0)
        tiff += lat_bytes + lon_bytes
    else:
        # GPS を持たない場合は IFD0 を空にする
        tiff += struct.pack(_fmt(order, "H"), 0) + struct.pack(_fmt(order, "I"), 0)
    app1_payload = exif_strip.EXIF_HEADER + tiff
    app1 = b"\xff\xe1" + struct.pack(">H", len(app1_payload) + 2) + app1_payload
    # SOS（長さ 8）の後に画像データ、EOI で閉じる
    sos = b"\xff\xda" + struct.pack(">H", 8) + b"\x01\x01\x00\x00\x3f\x00"
    scan = b"\x12\xff\x00\x34"
    return b"\xff\xd8" + app1 + sos + scan + b"\xff\xd9"


class TestStripGps(unittest.TestCase):
    # {"責務":{"test_gps_values_removed":"GPS の緯度・経度の値と IFD ポインタが残らず、長さが変わらないことを確かめる"},
    #  "処理":["GPS 入りの JPEG を組み立てる","strip_gps を呼ぶ","緯度と経度の値が出力に無いことと、ポインタが 0 であることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_gps_values_removed(self):
        src = _build_jpeg(gps=True)
        out = exif_strip.strip_gps(src)
        self.assertEqual(len(out), len(src))
        self.assertNotIn(_rationals(LAT_RATIONALS, "<"), out)
        self.assertNotIn(_rationals(LON_RATIONALS, "<"), out)
        self.assertEqual(struct.unpack_from("<I", out, GPS_POINTER_POS)[0], 0)
        # 画像データ（SOS から EOI まで）は変わらない
        self.assertEqual(out[-6:], src[-6:])

    # {"責務":{"test_big_endian_gps_removed":"ビッグエンディアンの Exif でも GPS の値が残らないことを確かめる"},
    #  "処理":["MM のバイト順で GPS 入りの JPEG を組み立てる","strip_gps を呼ぶ","緯度と経度の値が出力に無いことを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_big_endian_gps_removed(self):
        src = _build_jpeg(gps=True, order=">")
        out = exif_strip.strip_gps(src)
        self.assertNotIn(_rationals(LAT_RATIONALS, ">"), out)
        self.assertNotIn(_rationals(LON_RATIONALS, ">"), out)
        self.assertEqual(struct.unpack_from(">I", out, GPS_POINTER_POS)[0], 0)

    # {"責務":{"test_jpeg_without_gps_unchanged":"GPS を持たない JPEG は変更されないことを確かめる"},
    #  "処理":["GPS の無い JPEG を組み立てる","strip_gps を呼ぶ","出力が入力と同じであることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_jpeg_without_gps_unchanged(self):
        src = _build_jpeg(gps=False)
        self.assertEqual(exif_strip.strip_gps(src), src)

    # {"責務":{"test_bytearray_input_accepted":"bytearray の入力も受け付け、bytes を返すことを確かめる"},
    #  "処理":["bytearray で GPS 入りの JPEG を渡す","strip_gps の戻り値の型と値を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_bytearray_input_accepted(self):
        src = _build_jpeg(gps=True)
        out = exif_strip.strip_gps(bytearray(src))
        self.assertIsInstance(out, bytes)
        self.assertNotIn(_rationals(LAT_RATIONALS, "<"), out)

    # {"責務":{"test_non_jpeg_rejected":"JPEG でない入力（PNG・空・文字列）を ValueError にすることを確かめる"},
    #  "処理":["PNG の先頭・空のバイト列・文字列を渡す","いずれも ValueError になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_non_jpeg_rejected(self):
        for bad in (b"\x89PNG\r\n\x1a\n" + b"\x00" * 20, b"", b"\xff", "not bytes"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    exif_strip.strip_gps(bad)

    # {"責務":{"test_truncated_rejected":"途中で切れた JPEG を ValueError にすることを確かめる"},
    #  "処理":["半分・EOI の無い形・APP1 の途中で切ったデータを渡す","いずれも ValueError になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_truncated_rejected(self):
        src = _build_jpeg(gps=True)
        cases = {
            "半分": src[: len(src) // 2],
            "EOI なし": src[:-2],
            "APP1 の途中": src[:9],
            "SOI だけ": b"\xff\xd8",
            "SOS の前で終わる": src[:30],
        }
        for name, bad in cases.items():
            with self.subTest(case=name):
                with self.assertRaises(ValueError):
                    exif_strip.strip_gps(bad)

    # {"責務":{"test_no_scan_rejected":"画像データ（SOS）の無い JPEG を ValueError にすることを確かめる"},
    #  "処理":["SOI と EOI だけの列を渡す","ValueError になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_no_scan_rejected(self):
        with self.assertRaises(ValueError):
            exif_strip.strip_gps(b"\xff\xd8\xff\xd9")

    # {"責務":{"test_broken_gps_pointer_rejected":"GPS の IFD ポインタが範囲外の壊れた Exif を ValueError にすることを確かめる"},
    #  "処理":["GPS ポインタを範囲外の値に書き換える","strip_gps が ValueError になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_broken_gps_pointer_rejected(self):
        src = bytearray(_build_jpeg(gps=True))
        struct.pack_into("<I", src, GPS_POINTER_POS, 0x7FFFFFFF)
        with self.assertRaises(ValueError):
            exif_strip.strip_gps(bytes(src))


if __name__ == "__main__":
    unittest.main()
