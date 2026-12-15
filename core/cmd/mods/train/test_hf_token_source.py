# Hugging Face トークンの取得と伏せ字（U3718）の試験。HF_TOKEN だけを読むこと、伏せ字の置換え、例外文にトークンが出ないことを確かめる。
# {"責務":{"module":"token_from_env の読み取り範囲と None の扱い、redact の全出現の置換え、エラー文へのトークンの非混入"}}
import unittest

import hf_token_source

SECRET = "hf_example_secret_123"


class HfTokenSourceTest(unittest.TestCase):
    # {"責務":{"test_reads_only_hf_token":"HF_TOKEN だけを読み、他の変数は無視する"}}
    def test_reads_only_hf_token(self):
        env = {"OTHER": "nope", "HF_TOKEN": "  " + SECRET + "  "}
        self.assertEqual(hf_token_source.token_from_env(env), SECRET)

    # {"責務":{"test_missing_or_blank_is_none":"未設定と空白だけは None を返す"}}
    def test_missing_or_blank_is_none(self):
        self.assertIsNone(hf_token_source.token_from_env({}))
        self.assertIsNone(hf_token_source.token_from_env({"HF_TOKEN": "   "}))

    # {"責務":{"test_rejects_non_mapping":"対応表でない入力は ValueError にする"}}
    def test_rejects_non_mapping(self):
        with self.assertRaises(ValueError):
            hf_token_source.token_from_env(["HF_TOKEN", SECRET])

    # {"責務":{"test_rejects_non_string_without_leaking":"文字列でない値は ValueError にし、値を文字列に含めない"}}
    def test_rejects_non_string_without_leaking(self):
        with self.assertRaises(ValueError) as ctx:
            hf_token_source.token_from_env({"HF_TOKEN": 12345})
        self.assertNotIn("12345", str(ctx.exception))

    # {"責務":{"test_redact_removes_every_occurrence":"トークンの全出現を *** に置き換え、元の値を残さない"}}
    def test_redact_removes_every_occurrence(self):
        text = "url=x?token=" + SECRET + " again " + SECRET
        out = hf_token_source.redact(text, SECRET)
        self.assertNotIn(SECRET, out)
        self.assertEqual(out.count("***"), 2)

    # {"責務":{"test_redact_keeps_text_without_token":"トークンを含まない文字列は変えない"}}
    def test_redact_keeps_text_without_token(self):
        self.assertEqual(hf_token_source.redact("hello", SECRET), "hello")

    # {"責務":{"test_redact_rejects_empty_token":"空のトークンは全文字を壊すので ValueError にする"}}
    def test_redact_rejects_empty_token(self):
        with self.assertRaises(ValueError):
            hf_token_source.redact("abc", "")

    # {"責務":{"test_errors_do_not_contain_token":"例外文にトークンの値が含まれない"}}
    def test_errors_do_not_contain_token(self):
        cases = [
            lambda: hf_token_source.token_from_env({"HF_TOKEN": 999}),
            lambda: hf_token_source.token_from_env("x" + SECRET),
            lambda: hf_token_source.redact(SECRET, None),
            lambda: hf_token_source.redact(None, SECRET),
        ]
        for call in cases:
            with self.assertRaises(ValueError) as ctx:
                call()
            self.assertNotIn(SECRET, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
