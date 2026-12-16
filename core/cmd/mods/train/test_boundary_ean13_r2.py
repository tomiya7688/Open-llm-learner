# V4134 EAN-13 のチェックディジット不一致の試験（other_tools.ean_check と barcode_read.read_ean13）。外部通信はしない。
import unittest

import barcode_read as br
import other_tools as ot

# EAN-13 の標準の符号表（A・B は左側、C は右側）。digit 0〜9 の順。
_A = ("0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011")
_B = ("0100111", "0110011", "0011011", "0100001", "0011101", "0111001", "0000101", "0010001", "0001001", "0010111")
_C = ("1110010", "1100110", "1101100", "1000010", "1011100", "1001110", "1010000", "1000100", "1001000", "1110100")
# 先頭の桁ごとの左側（2 桁目〜7 桁目）の A・B の並び。先頭 4 は ABAABB。
_PARITY = {"4": "ABAABB"}


# {"責務":{"_encode_ean13":"13 桁の数字（先頭 4）から、95 要素の 0・1 の列を作る（試験用の符号化）"},
#  "処理":["左 6 桁を並びに従って A か B の表で符号化する","中央の区切り 01010 と右 6 桁の C 表を並べ、両端の保護バー 101 を付ける"],
#  "引数":{"digits":"13 桁の数字の文字列（先頭は 4）"},"戻り値":{"list":"0・1 の整数の列（95 要素）"},"副作用":{},"エラー":[]}
def _encode_ean13(digits):
    bits = [1, 0, 1]
    for k, kind in enumerate(_PARITY[digits[0]]):
        table = _A if kind == "A" else _B
        bits += [int(c) for c in table[int(digits[1 + k])]]
    bits += [0, 1, 0, 1, 0]
    for d in digits[7:13]:
        bits += [int(c) for c in _C[int(d)]]
    bits += [1, 0, 1]
    return bits


# {"責務":{"EanCheckDigitBoundaryTest":"EAN-13 の検査数字の不一致を、表示用の検査と読み取りの両方で拒否することを確かめる"}}
class EanCheckDigitBoundaryTest(unittest.TestCase):
    # {"責務":{"test_ean_check_mismatch_reported":"最後の桁が検査数字と違う EAN-13 は無効と表示し、期待する検査数字を示すことを確かめる"},
    #  "処理":["4901234567890（正しくは 4）を検査し、有効が False、検査数字が 4 になることを確かめる"],"引数":{},"戻り値":[]}
    def test_ean_check_mismatch_reported(self):
        got = ot.ean_check("4901234567890")
        self.assertFalse(got["内訳"]["有効"])
        self.assertEqual(got["内訳"]["検査数字"], "4")
        self.assertEqual(got["内訳"]["形式"], "EAN-13（JAN）")

    # {"責務":{"test_ean_check_valid_control":"正しい検査数字の EAN-13 は有効と表示することを確かめる"},
    #  "処理":["4901234567894 を検査し、有効が True になることを確かめる（対照）"],"引数":{},"戻り値":[]}
    def test_ean_check_valid_control(self):
        got = ot.ean_check("4901234567894")
        self.assertTrue(got["内訳"]["有効"])

    # {"責務":{"test_ean_check_digit_wrong_length_rejected":"検査数字を求める数字の桁数が 12 でない時は ValueError になることを確かめる"},
    #  "処理":["11 桁の数字を ean_check_digit に渡し、ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_ean_check_digit_wrong_length_rejected(self):
        with self.assertRaises(ValueError):
            ot.ean_check_digit("49012345678")

    # {"責務":{"test_read_ean13_mismatch_rejected":"検査数字が合わない符号化は読み取りを拒否し、理由に検査数字の不一致を返すことを確かめる"},
    #  "処理":["4901234567890 を符号化して read_ean13 に渡し、ok が False・理由が検査数字の不一致になることを確かめる"],"引数":{},"戻り値":[]}
    def test_read_ean13_mismatch_rejected(self):
        got = br.read_ean13(_encode_ean13("4901234567890"))
        self.assertEqual(got, {"ok": False, "reason": "検査数字が合わない"})

    # {"責務":{"test_read_ean13_valid_control":"正しい検査数字の符号化は 13 桁として読めることを確かめる（対照）"},
    #  "処理":["4901234567894 を符号化して read_ean13 に渡し、ok が True・code が一致することを確かめる"],"引数":{},"戻り値":[]}
    def test_read_ean13_valid_control(self):
        got = br.read_ean13(_encode_ean13("4901234567894"))
        self.assertEqual(got, {"ok": True, "code": "4901234567894"})


if __name__ == "__main__":
    unittest.main()
