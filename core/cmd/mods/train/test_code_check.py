#!/usr/bin/env python3
# コードの検査番号の確認（U2903）の試験: EAN-13 と ISBN-13 の判定、区切りの除去、検査番号の合否、拒否する入力。
# {"責務":{"CodeCheckTest":"check_code が番号の種類と検査番号の合否を返し、桁数や文字の不正を ValueError で拒否することを確かめる"},
#  "処理":["EAN-13 の正しい番号を確かめる","ISBN-13 の判定（978・979）と区切りの除去を確かめる","検査番号が合わない時の valid を確かめる","桁数・文字・型の拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import code_check  # noqa: E402


class CodeCheckTest(unittest.TestCase):
    # {"責務":{"test_valid_ean13":"検査番号が合う EAN-13 を EAN-13 として valid と返すことを確かめる"},"処理":["4006381333931 を確かめる","種類が EAN-13 で valid が true であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_valid_ean13(self):
        result = code_check.check_code("4006381333931")
        self.assertEqual(result, {"digits": "4006381333931", "kind": "EAN-13", "valid": True})

    # {"責務":{"test_isbn13_with_hyphens":"978 で始まる番号をハイフン付きで受け、ISBN-13 として確かめる"},"処理":["978-4-00-000000-0 を確かめる","数字だけの digits と ISBN-13 と valid を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_isbn13_with_hyphens(self):
        result = code_check.check_code("978-4-00-000000-0")
        self.assertEqual(result, {"digits": "9784000000000", "kind": "ISBN-13", "valid": True})

    # {"責務":{"test_isbn_prefix_979_and_spaces":"979 で始まる番号を空白付きで受け、ISBN-13 と判定することを確かめる"},"処理":["979 で始まる番号を空白区切りで作る","ISBN-13 と判定されることを確かめる（検査番号は計算値に合わせる）"],"引数":[],"戻り値":[],"副作用":{}}
    def test_isbn_prefix_979_with_spaces(self):
        base = "979400000000"
        total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(base))
        check = (10 - total % 10) % 10
        digits = base + str(check)
        spaced = "%s %s %s" % (digits[:3], digits[3:9], digits[9:])
        result = code_check.check_code(spaced)
        self.assertEqual(result["digits"], digits)
        self.assertEqual(result["kind"], "ISBN-13")
        self.assertTrue(result["valid"])

    # {"責務":{"test_wrong_check_digit_is_invalid":"検査番号が合わない時は例外にせず valid を false にすることを確かめる"},"処理":["4006381333932 を確かめる","valid が false であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_wrong_check_digit_is_invalid(self):
        result = code_check.check_code("4006381333932")
        self.assertFalse(result["valid"])
        self.assertEqual(result["kind"], "EAN-13")

    # {"責務":{"test_reject_wrong_length":"12 桁と 14 桁の番号を ValueError で拒否することを確かめる（境界）"},"処理":["12 桁と 14 桁で呼ぶ","どちらも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_wrong_length(self):
        with self.assertRaises(ValueError):
            code_check.check_code("400638133393")
        with self.assertRaises(ValueError):
            code_check.check_code("40063813339311")

    # {"責務":{"test_reject_non_digit":"数字以外の文字が残る番号を ValueError で拒否することを確かめる"},"処理":["文字 A を含む番号と全角の数字を含む番号で呼ぶ","どちらも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_non_digit_characters(self):
        with self.assertRaises(ValueError):
            code_check.check_code("400638133393A")
        with self.assertRaises(ValueError):
            code_check.check_code("４００６３８１３３３９３１")

    # {"責務":{"test_reject_empty_and_non_string":"空の入力と文字列以外の入力を ValueError で拒否することを確かめる（境界）"},"処理":["空文字・空白のみ・数値で呼ぶ","すべて ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_empty_and_non_string(self):
        with self.assertRaises(ValueError):
            code_check.check_code("")
        with self.assertRaises(ValueError):
            code_check.check_code(" - ")
        with self.assertRaises(ValueError):
            code_check.check_code(4006381333931)


if __name__ == "__main__":
    unittest.main()
