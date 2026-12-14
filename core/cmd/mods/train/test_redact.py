# 個人情報の伏せ字（redact.py, U1904）の試験。架空の番号とメールだけを使う。
import unittest

import redact


# {"責務":{"RedactTest":"電話・メール・郵便番号の検出と伏せ字、伏せられない数字を確かめる"},
#  "処理":["種類ごとに検出の位置と件数を確かめる","年号や金額は伏せられないことを確かめる"],
#  "引数":{},"戻り値":{"型":"なし（unittest の試験クラス）"},"副作用":{}}
class RedactTest(unittest.TestCase):

    # {"責務":{"test_phone_fixed_hyphen":"ハイフン付きの固定電話を検出する"},
    #  "処理":["03-1234-5678 を含む文を調べる","電話として一件、位置が正しいことを確かめる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{}}
    def test_phone_fixed_hyphen(self):
        text = "連絡先は03-1234-5678です。"
        found = redact.find_personal(text)
        self.assertEqual(found, [{"start": 4, "end": 16, "kind": "phone"}])

    # {"責務":{"test_phone_fixed_no_hyphen":"ハイフンなしの固定電話を検出する"},
    #  "処理":["0312345678 を含む文を調べる","電話として検出されることを確かめる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{}}
    def test_phone_fixed_no_hyphen(self):
        found = redact.find_personal("TEL 0312345678")
        self.assertEqual([f["kind"] for f in found], ["phone"])

    # {"責務":{"test_phone_mobile":"携帯電話のハイフン付きとなしの両方を検出する"},
    #  "処理":["090-1234-5678 と 09012345678 を調べる","どちらも電話として検出されることを確かめる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{}}
    def test_phone_mobile(self):
        for text in ("携帯 090-1234-5678", "携帯 09012345678"):
            with self.subTest(text=text):
                found = redact.find_personal(text)
                self.assertEqual([f["kind"] for f in found], ["phone"])

    # {"責務":{"test_email":"メールアドレスを検出し、伏せ字にする"},
    #  "処理":["example.com のアドレスを含む文を調べる","email として検出され、＊に置き換わることを確かめる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{}}
    def test_email(self):
        text = "宛先 taro.example@example.com まで"
        found = redact.find_personal(text)
        self.assertEqual([f["kind"] for f in found], ["email"])
        self.assertEqual(redact.mask(text), ("宛先 ＊ まで", 1))

    # {"責務":{"test_postal_with_mark":"〒の付いた郵便番号を検出する"},
    #  "処理":["〒100-0001 と 〒1000001 を調べる","どちらも postal として検出されることを確かめる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{}}
    def test_postal_with_mark(self):
        for text in ("〒100-0001 東京都", "〒1000001 東京都"):
            with self.subTest(text=text):
                found = redact.find_personal(text)
                self.assertEqual(len(found), 1)
                self.assertEqual(found[0]["start"], 0)
                self.assertEqual(found[0]["end"], text.index(" "))
                self.assertEqual(found[0]["kind"], "postal")

    # {"責務":{"test_postal_without_mark":"〒のないハイフン付きの郵便番号を検出する"},
    #  "処理":["123-4567 を含む文を調べる","postal として検出されることを確かめる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{}}
    def test_postal_without_mark(self):
        found = redact.find_personal("郵便 123-4567 宛て")
        self.assertEqual(found, [{"start": 3, "end": 11, "kind": "postal"}])

    # {"責務":{"test_numbers_not_masked":"年号・金額・件数などの数字列は伏せられないことを確かめる"},
    #  "処理":["2026年12月14日、2026/12/14、1,250,000円、3,000円、12345 を調べる","どれも検出が 0 件であることを確かめる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{}}
    def test_numbers_not_masked(self):
        for text in ("2026年12月14日", "2026/12/14", "合計 1,250,000円", "価格 3,000円", "番号 12345", "1234-5678"):
            with self.subTest(text=text):
                self.assertEqual(redact.find_personal(text), [])
                self.assertEqual(redact.mask(text), (text, 0))

    # {"責務":{"test_count_and_mask":"複数の個人情報の件数と伏せ字後の文字列を確かめる"},
    #  "処理":["電話・メール・郵便番号を一つの文に入れる","件数が 3 で、各箇所が＊に置き換わることを確かめる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{}}
    def test_count_and_mask(self):
        text = "〒100-0001、03-1234-5678、taro@example.com（2026年）"
        masked, count = redact.mask(text)
        self.assertEqual(count, 3)
        self.assertEqual(masked, "＊、＊、＊（2026年）")
        self.assertEqual([f["kind"] for f in redact.find_personal(text)], ["postal", "phone", "email"])

    # {"責務":{"test_empty_text":"空の文字列を正しく扱う"},
    #  "処理":["空の文字列を find_personal と mask に渡す","空の一覧と、件数 0 の空文字列を確かめる"],
    #  "引数":{},"戻り値":{"型":"なし"},"副作用":{}}
    def test_empty_text(self):
        self.assertEqual(redact.find_personal(""), [])
        self.assertEqual(redact.mask(""), ("", 0))


if __name__ == "__main__":
    unittest.main()
