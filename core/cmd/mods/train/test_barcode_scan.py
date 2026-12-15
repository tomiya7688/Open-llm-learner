# 二値画像からの EAN-13 行の切り出し（barcode_scan.py）の試験（U3503）。閾値の求め方、行の選び方、入力の拒否を確かめる。
# 符号化の表は barcode_read の表を使い、試験用の EAN-13 の 0/1 の列を組み立てる。
import unittest

import barcode_read
import barcode_scan


# {"責務":"EAN-13 の 13 桁を 0/1 の int の列（95 要素、黒が 1）にする。試験用の符号化（検査数字は呼び出し側で正しいものを渡す）",
#  "処理":["先頭の桁からパリティの並びを引き、左 6 桁を A 表か B 表で符号化する","保護バー・中央・右 6 桁（C 表）・終端を並べる"],
#  "引数":{"digits":"13 桁の数字の文字列（検査数字が正しいもの）"},
#  "戻り値":{"list":"95 要素の 0 と 1 の int の列"},
#  "副作用":"なし",
#  "エラー":{}}
def _encode(digits):
    first = int(digits[0])
    parity = [k for k, v in barcode_read._FIRST_DIGIT_PARITY.items() if v == first][0]
    bits = "101"
    for k in range(6):
        d = int(digits[1 + k])
        table = barcode_read._TABLE_A if parity[k] == "A" else barcode_read._TABLE_B
        bits += table[d]
    bits += "01010"
    for k in range(6):
        bits += barcode_read._TABLE_C[int(digits[7 + k])]
    bits += "101"
    return [int(c) for c in bits]


# {"責務":"EAN-13 の列を、白い余白で囲んだ一行の輝度の列にする（黒は 0、白は 255）",
#  "処理":["余白 10 画素の白を前後に付ける","0/1 の列の 1 を輝度 0、0 を輝度 255 にする"],
#  "引数":{"bits":"0 と 1 の int の列"},
#  "戻り値":{"list":"輝度の int の列"},
#  "副作用":"なし",
#  "エラー":{}}
def _row_from_bits(bits):
    return [255] * 10 + [0 if b == 1 else 255 for b in bits] + [255] * 10


# {"責務":{"OtsuThresholdTest":"大津の閾値の求め方と、入力の拒否を確かめる"}}
class OtsuThresholdTest(unittest.TestCase):

    # {"責務":{"test_two_clusters_split":"黒と白の二つの山で、閾値が二つの山の間にあることを確かめる"}}
    def test_two_clusters_split(self):
        gray = [[10, 12, 200], [11, 205, 198]]
        t = barcode_scan.otsu_threshold(gray)
        self.assertTrue(12 <= t < 198)

    # {"責務":{"test_uniform_image_returns_that_value":"全画素が同じ輝度なら、その輝度を返すことを確かめる"}}
    def test_uniform_image_returns_that_value(self):
        self.assertEqual(barcode_scan.otsu_threshold([[77, 77], [77, 77]]), 77)

    # {"責務":{"test_result_in_range":"閾値が 0 から 255 の int であることを確かめる"}}
    def test_result_in_range(self):
        t = barcode_scan.otsu_threshold([[0, 255], [255, 0]])
        self.assertIsInstance(t, int)
        self.assertTrue(0 <= t <= 255)

    # {"責務":{"test_input_not_modified":"引数の画像を書き換えないことを確かめる"}}
    def test_input_not_modified(self):
        gray = [[1, 2], [3, 4]]
        barcode_scan.otsu_threshold(gray)
        self.assertEqual(gray, [[1, 2], [3, 4]])

    # {"責務":{"test_invalid_input_raises":"空・不揃い・範囲外・bool・float・文字列が ValueError になることを確かめる"}}
    def test_invalid_input_raises(self):
        bad = [
            [],
            [[]],
            [[1, 2], [3]],
            [[256]],
            [[-1]],
            [[True]],
            [[1.0]],
            [["7"]],
            "abc",
            None,
        ]
        for gray in bad:
            with self.subTest(gray=gray):
                with self.assertRaises(ValueError):
                    barcode_scan.otsu_threshold(gray)


# {"責務":{"ScanRowsTest":"EAN-13 の行の切り出し（ガードのある行の選択・読み取り・失敗の理由）と、入力の拒否を確かめる"}}
class ScanRowsTest(unittest.TestCase):

    # {"責務":{"test_reads_code_from_barcode_row":"白い行の間にある EAN-13 の行を見つけ、13 桁を読めることを確かめる"}}
    def test_reads_code_from_barcode_row(self):
        code = "5901234123457"
        blank = [255] * 115
        gray = [blank, _row_from_bits(_encode(code)), blank]
        res = barcode_scan.scan_rows(gray)
        self.assertTrue(res["ok"])
        self.assertEqual(res["code"], code)
        self.assertEqual(res["row"], 1)
        # 返す 0/1 の列は、黒を 1 にした行全体（余白を含む）
        self.assertEqual(res["bits"], [1 if v == 0 else 0 for v in gray[1]])

    # {"責務":{"test_agrees_with_read_ean13":"切り出した 0/1 の列を barcode_read.read_ean13 に渡すと同じ 13 桁になることを確かめる"}}
    def test_agrees_with_read_ean13(self):
        code = "4006381333931"
        gray = [[255] * 115, _row_from_bits(_encode(code)), [255] * 115]
        res = barcode_scan.scan_rows(gray)
        self.assertEqual(barcode_read.read_ean13(res["bits"])["code"], code)

    # {"責務":{"test_no_guard_gives_not_ok":"ガードのある行が無ければ ok が False になり、理由が返ることを確かめる"}}
    def test_no_guard_gives_not_ok(self):
        res = barcode_scan.scan_rows([[255] * 50, [0, 255] * 25])
        self.assertFalse(res["ok"])
        self.assertIn("reason", res)

    # {"責務":{"test_guard_but_bad_checksum_gives_not_ok":"ガードはあるが検査数字が合わない行は ok が False になることを確かめる"}}
    def test_guard_but_bad_checksum_gives_not_ok(self):
        bits = _encode("5901234123457")
        # 検査数字の桁（右 6 桁の最後）を崩し、読めない行にする
        bits[-10:-3] = _encode("5901234123450")[-10:-3]
        res = barcode_scan.scan_rows([_row_from_bits(bits)])
        self.assertFalse(res["ok"])

    # {"責務":{"test_row_too_short_gives_not_ok":"95 要素に満たない行は候補にならず ok が False になることを確かめる"}}
    def test_row_too_short_gives_not_ok(self):
        res = barcode_scan.scan_rows([[0] * 20])
        self.assertFalse(res["ok"])

    # {"責務":{"test_invalid_input_raises":"不正な画像が ValueError になることを確かめる"}}
    def test_invalid_input_raises(self):
        for gray in ([], [[]], [[1], [2, 3]], [[300]], None):
            with self.subTest(gray=gray):
                with self.assertRaises(ValueError):
                    barcode_scan.scan_rows(gray)


# {"責務":{"OtsuBoundaryTest":"大津の閾値が境界の画像（全部白・全部黒・同じ輝度・一行）で 0 から 255 の int になることを確かめる"}}
class OtsuBoundaryTest(unittest.TestCase):

    # {"責務":{"test_all_white_returns_255":"全部白の画像の閾値が 255 の int になることを確かめる"}}
    def test_all_white_returns_255(self):
        t = barcode_scan.otsu_threshold([[255] * 8 for _ in range(4)])
        self.assertIsInstance(t, int)
        self.assertEqual(t, 255)

    # {"責務":{"test_all_black_returns_0":"全部黒の画像の閾値が 0 の int になることを確かめる"}}
    def test_all_black_returns_0(self):
        t = barcode_scan.otsu_threshold([[0] * 8 for _ in range(4)])
        self.assertIsInstance(t, int)
        self.assertEqual(t, 0)

    # {"責務":{"test_uniform_any_level_returns_it":"同じ輝度の画像は、端の値を含むどの輝度もそのまま閾値になることを確かめる"}}
    def test_uniform_any_level_returns_it(self):
        for v in (0, 1, 128, 254, 255):
            with self.subTest(v=v):
                t = barcode_scan.otsu_threshold([[v] * 5])
                self.assertIsInstance(t, int)
                self.assertEqual(t, v)

    # {"責務":{"test_single_row_in_range":"行が一つだけの画像の閾値が 0 から 255 の int であることを確かめる"}}
    def test_single_row_in_range(self):
        t = barcode_scan.otsu_threshold([[0, 50, 200, 255]])
        self.assertIsInstance(t, int)
        self.assertTrue(0 <= t <= 255)


# {"責務":{"ScanRowsBoundaryTest":"全部白・全部黒・同じ輝度・一行だけの画像で、scan_rows が誤った番号を返さず ok False を返すことを確かめる"}}
class ScanRowsBoundaryTest(unittest.TestCase):

    # {"責務":{"test_all_white_gives_not_ok":"全部白の画像が ok False になり、row を返さないことを確かめる"}}
    def test_all_white_gives_not_ok(self):
        res = barcode_scan.scan_rows([[255] * 115 for _ in range(3)])
        self.assertFalse(res["ok"])
        self.assertIn("reason", res)
        self.assertNotIn("row", res)

    # {"責務":{"test_all_black_gives_not_ok":"全部黒の画像が ok False になり、row を返さないことを確かめる"}}
    def test_all_black_gives_not_ok(self):
        res = barcode_scan.scan_rows([[0] * 115 for _ in range(3)])
        self.assertFalse(res["ok"])
        self.assertIn("reason", res)
        self.assertNotIn("row", res)

    # {"責務":{"test_uniform_gray_gives_not_ok":"全画素が同じ輝度の画像が、どの輝度でも ok False になることを確かめる"}}
    def test_uniform_gray_gives_not_ok(self):
        for v in (1, 128, 200, 254):
            with self.subTest(v=v):
                res = barcode_scan.scan_rows([[v] * 115 for _ in range(3)])
                self.assertFalse(res["ok"])
                self.assertNotIn("row", res)

    # {"責務":{"test_single_blank_row_gives_not_ok":"行が一つだけで白の画像が ok False になることを確かめる"}}
    def test_single_blank_row_gives_not_ok(self):
        res = barcode_scan.scan_rows([[255] * 115])
        self.assertFalse(res["ok"])
        self.assertNotIn("row", res)

    # {"責務":{"test_single_short_row_gives_not_ok":"行が一つだけで 95 要素に満たない画像が ok False になることを確かめる"}}
    def test_single_short_row_gives_not_ok(self):
        res = barcode_scan.scan_rows([[0, 255] * 10])
        self.assertFalse(res["ok"])
        self.assertNotIn("row", res)

    # {"責務":{"test_single_barcode_row_gives_row_zero":"行が一つだけで EAN-13 の行なら、番号 0 の行として読めることを確かめる"}}
    def test_single_barcode_row_gives_row_zero(self):
        code = "5901234123457"
        res = barcode_scan.scan_rows([_row_from_bits(_encode(code))])
        self.assertTrue(res["ok"])
        self.assertEqual(res["row"], 0)
        self.assertEqual(res["code"], code)


if __name__ == "__main__":
    unittest.main()
