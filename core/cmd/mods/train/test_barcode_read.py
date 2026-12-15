#!/usr/bin/env python3
# バーコードの読み取り（U3310）の試験: 既知の EAN-13 のエンコードと読み戻し、検査数字の不一致、読めない列、拒否する入力を確かめる。
# {"責務":{"BarcodeReadTest":"read_ean13 が EAN-13 を読み戻し、読めない時は ok を false に、不正な入力は ValueError にすることを確かめる"},
#  "処理":["試験内のエンコーダで作った列を読み戻して一致を確かめる","検査数字を一桁変えた列が ok を false にすることを確かめる","保護バーや区切りが違う列、余白のある列を確かめる","0 と 1 以外・bool・短い列・列でない入力の拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import barcode_read  # noqa: E402

# 試験内に持つ EAN-13 の標準の表（モジュールとは別に書き、互いに照合する）
_A = ("0001101", "0011001", "0010011", "0111101", "0100011",
      "0110001", "0101111", "0111011", "0110111", "0001011")
_B = ("0100111", "0110011", "0011011", "0100001", "0011101",
      "0111001", "0000101", "0010001", "0001001", "0010111")
_C = ("1110010", "1100110", "1101100", "1000010", "1011100",
      "1001110", "1010000", "1000100", "1001000", "1110100")
# 最初の桁ごとの左 6 桁の並び（A は奇数、B は偶数）
_PARITY = {
    0: "AAAAAA", 1: "AABABB", 2: "AABBAB", 3: "AABBBA", 4: "ABAABB",
    5: "ABBAAB", 6: "ABBBAA", 7: "ABABAB", 8: "ABABBA", 9: "ABBABA",
}


# {"責務":{"_check_digit":"試験用に先頭 12 桁から検査数字を計算する"},
#  "処理":["奇数位置に 1、偶数位置に 3 を掛けて合計する","10 で割った余りを 10 から引き、10 の位を外す"],
#  "引数":{"digits12":"先頭 12 桁の文字列"},"戻り値":{"型":"int","値":"検査数字"},"副作用":{},"エラー":{}}
def _check_digit(digits12):
    # 0 から数えて偶数の位置は 1 倍、奇数の位置は 3 倍
    total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(digits12))
    return (10 - total % 10) % 10


# {"責務":{"encode_ean13":"13 桁の EAN-13 を 95 要素の 0 と 1 の列（黒が 1）にエンコードする"},
#  "処理":["最初の桁から左 6 桁の A/B の並びを決める","保護バー 101、左 6 桁、中央 01010、右 6 桁、終端 101 の順に並べる"],
#  "引数":{"digits":"13 桁の数字の文字列（検査数字は正しい値を渡す）"},
#  "戻り値":{"型":"list","値":"0 と 1 の int の列 95 要素"},
#  "副作用":{},
#  "エラー":{"ValueError":"13 桁の数字でない時（試験用の簡易な確認）"}}
def encode_ean13(digits):
    # 試験用のエンコーダは桁数と数字だけを確かめる
    if len(digits) != 13 or not digits.isdigit():
        raise ValueError("13 桁の数字で指定してください")
    bits = [1, 0, 1]
    pattern = _PARITY[int(digits[0])]
    for k in range(6):
        table = _A if pattern[k] == "A" else _B
        bits += [int(c) for c in table[int(digits[1 + k])]]
    bits += [0, 1, 0, 1, 0]
    for k in range(6):
        bits += [int(c) for c in _C[int(digits[7 + k])]]
    bits += [1, 0, 1]
    return bits


# {"責務":{"_with_check":"先頭 12 桁に正しい検査数字を付けた 13 桁を返す"},
#  "処理":["_check_digit で検査数字を求める","先頭 12 桁に付けて返す"],
#  "引数":{"digits12":"先頭 12 桁の文字列"},"戻り値":{"型":"str","値":"13 桁の文字列"},"副作用":{},"エラー":{}}
def _with_check(digits12):
    return digits12 + str(_check_digit(digits12))


class BarcodeReadTest(unittest.TestCase):
    # {"責務":{"test_known_ean13_round_trip":"既知の EAN-13 をエンコードして読み戻すと同じ番号になることを確かめる"},"処理":["4006381333931 をエンコードして読み戻す","code が一致し ok が true であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_known_ean13_round_trip(self):
        result = barcode_read.read_ean13(encode_ean13("4006381333931"))
        self.assertEqual(result, {"ok": True, "code": "4006381333931"})

    # {"責務":{"test_round_trip_all_first_digits":"最初の桁 0 から 9 まで全部の並びで読み戻せることを確かめる"},"処理":["最初の桁を変えた番号を 10 通り作る","すべて読み戻して一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_round_trip_all_first_digits(self):
        for first in range(10):
            digits = _with_check(str(first) + "590123412345"[:11])
            with self.subTest(first=first):
                result = barcode_read.read_ean13(encode_ean13(digits))
                self.assertEqual(result, {"ok": True, "code": digits})

    # {"責務":{"test_round_trip_with_quiet_zone":"前後に余白（0 の並び）がある列でも保護バーを探して読めることを確かめる"},"処理":["前に 7 要素、後ろに 9 要素の 0 を足す","同じ番号が読めることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_round_trip_with_quiet_zone(self):
        bits = [0] * 7 + encode_ean13("4901234567894") + [0] * 9
        result = barcode_read.read_ean13(bits)
        self.assertEqual(result, {"ok": True, "code": "4901234567894"})

    # {"責務":{"test_tuple_input_accepted":"list の代わりに tuple で渡しても読めることを確かめる"},"処理":["tuple に変えた列を読む","同じ番号になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_tuple_input_accepted(self):
        result = barcode_read.read_ean13(tuple(encode_ean13("5901234123457")))
        self.assertEqual(result, {"ok": True, "code": "5901234123457"})

    # {"責務":{"test_wrong_check_digit_fails":"検査数字を一桁変えて符号化した列は ok を false にし、理由を返すことを確かめる"},"処理":["4006381333932（検査数字が 2）をエンコードする","ok が false で reason に検査数字が入ることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_wrong_check_digit_fails(self):
        result = barcode_read.read_ean13(encode_ean13("4006381333932"))
        self.assertFalse(result["ok"])
        self.assertIn("検査数字", result["reason"])
        self.assertNotIn("code", result)

    # {"責務":{"test_flipped_bit_in_digit_fails":"数字の部分の 1 ビットを反転すると読めず ok を false にすることを確かめる"},"処理":["正しい列の左 6 桁の先頭ビットを反転する","ok が false になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_flipped_bit_in_digit_fails(self):
        bits = encode_ean13("4006381333931")
        bits[3] ^= 1
        result = barcode_read.read_ean13(bits)
        self.assertFalse(result["ok"])
        self.assertIn("reason", result)

    # {"責務":{"test_bad_center_guard_fails":"中央の区切りが 01010 でない列は読まず ok を false にすることを確かめる"},"処理":["中央の区切りの 1 ビットを反転する","ok が false で中央の区切りの理由になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_bad_center_guard_fails(self):
        bits = encode_ean13("4006381333931")
        bits[45] ^= 1
        result = barcode_read.read_ean13(bits)
        self.assertEqual(result["ok"], False)
        self.assertIn("中央", result["reason"])

    # {"責務":{"test_bad_end_guard_fails":"終端の保護バーが違う列は ok を false にすることを確かめる"},"処理":["終端の先頭ビットを反転する","ok が false になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_bad_end_guard_fails(self):
        bits = encode_ean13("4006381333931")
        bits[92] ^= 1
        result = barcode_read.read_ean13(bits)
        self.assertFalse(result["ok"])

    # {"責務":{"test_unreadable_rows_return_false":"保護バーが無い列や表に無い並びの列は例外にせず ok を false にすることを確かめる"},"処理":["すべて 0 の列と、すべて 1 の列を読む","どちらも ok が false で reason があることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_unreadable_rows_return_false(self):
        for bits in ([0] * 95, [1] * 95):
            with self.subTest(first=bits[0]):
                result = barcode_read.read_ean13(bits)
                self.assertEqual(result["ok"], False)
                self.assertIn("reason", result)

    # {"責務":{"test_invalid_pattern_in_left_fails":"左 6 桁のどれかが A/B の表に無い並びなら読めず ok を false にすることを確かめる"},"処理":["左 1 桁目の 7 要素を 1111111 に変える","ok が false で表にない理由になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_invalid_pattern_in_left_fails(self):
        bits = encode_ean13("4006381333931")
        bits[3:10] = [1] * 7
        result = barcode_read.read_ean13(bits)
        self.assertFalse(result["ok"])
        self.assertIn("表にない", result["reason"])

    # {"責務":{"test_rejects_non_binary_values":"0 と 1 以外の値を含む列は ValueError にすることを確かめる"},"処理":["要素の一つを 2 にする","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_rejects_non_binary_values(self):
        bits = encode_ean13("4006381333931")
        bits[10] = 2
        with self.assertRaises(ValueError):
            barcode_read.read_ean13(bits)

    # {"責務":{"test_rejects_bool_elements":"bool の要素を含む列は ValueError にすることを確かめる"},"処理":["要素の一つを True にする","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_rejects_bool_elements(self):
        bits = encode_ean13("4006381333931")
        bits[0] = True
        with self.assertRaises(ValueError):
            barcode_read.read_ean13(bits)

    # {"責務":{"test_rejects_short_input":"95 要素に足りない列は ValueError にすることを確かめる"},"処理":["正しい列の末尾を一つ削る（94 要素）","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_rejects_short_input(self):
        bits = encode_ean13("4006381333931")[:94]
        with self.assertRaises(ValueError):
            barcode_read.read_ean13(bits)

    # {"責務":{"test_rejects_non_sequence":"列でない入力（文字列や None）は ValueError にすることを確かめる"},"処理":["文字列と None を渡す","どちらも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_rejects_non_sequence(self):
        for bad in ("0" * 95, None):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(ValueError):
                    barcode_read.read_ean13(bad)


if __name__ == "__main__":
    unittest.main()
