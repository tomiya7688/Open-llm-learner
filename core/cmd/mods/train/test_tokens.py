# 利用者ごとの配信トークンの試験（U543）。
# {"責務":{"test_tokens":"tokens.py の読み取り・照合の振る舞いを確かめる"},"処理":["書式・長さ・重複の検査","Bearer からの利用者の特定"],"引数":{},"戻り値":"なし","副作用":"なし"}
import os
import tempfile
import unittest

import tokens

A = "alice-token-0123456789"
B = "bob-token-0123456789ab"


class TokensTest(unittest.TestCase):
    # {"責務":{"TokensTest":"tokens の試験"},"引数":{},"戻り値":{},"副作用":{}}
    def test_parse_newline_and_comma(self):
        self.assertEqual(tokens.parse_tokens(f"alice={A}\nbob={B}"), {"alice": A, "bob": B})
        self.assertEqual(tokens.parse_tokens(f" alice={A} , bob={B},\n"), {"alice": A, "bob": B})
        self.assertEqual(tokens.parse_tokens(None), {})

    def test_token_may_contain_equals(self):
        self.assertEqual(tokens.parse_tokens("a=" + "x=" * 10), {"a": "x=" * 10})

    def test_short_token_and_bad_name_rejected_without_value(self):
        with self.assertRaises(ValueError) as cm:
            tokens.parse_tokens("alice=short-secret")
        self.assertNotIn("short-secret", str(cm.exception))
        for bad in ("=" + A, "no-equals", "bad name=" + A, "x" * 33 + "=" + A):
            with self.assertRaises(ValueError):
                tokens.parse_tokens(bad)

    def test_duplicates_rejected(self):
        with self.assertRaises(ValueError):
            tokens.parse_tokens(f"a={A},a={B}")
        with self.assertRaises(ValueError) as cm:
            tokens.parse_tokens(f"a={A},b={A}")
        self.assertNotIn(A, str(cm.exception))

    def test_load_from_env_merges_single_as_default(self):
        env = {"OLL_SERVE_TOKENS": f"alice={A}", "OLL_SERVE_TOKEN": B}
        self.assertEqual(tokens.load_from_env(env), {"alice": A, "default": B})
        self.assertEqual(tokens.load_from_env({"OLL_SERVE_TOKEN": B}), {"default": B})
        self.assertEqual(tokens.load_from_env({}), {})

    def test_load_from_env_rejects_short_single_and_default_clash(self):
        with self.assertRaises(ValueError):
            tokens.load_from_env({"OLL_SERVE_TOKEN": "short"})
        with self.assertRaises(ValueError):
            tokens.load_from_env({"OLL_SERVE_TOKENS": f"default={A}", "OLL_SERVE_TOKEN": B})

    def test_token_file_is_read_with_env_tokens(self):
        # U569: OLL_SERVE_TOKENS_FILE の表と OLL_SERVE_TOKENS の表を合わせて作る
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "tokens.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"bob={B}\n")
            env = {"OLL_SERVE_TOKENS": f"alice={A}", tokens.FILE_ENV: path}
            self.assertEqual(tokens.load_from_env(env), {"alice": A, "bob": B})
            self.assertEqual(tokens.load_from_env({tokens.FILE_ENV: path}), {"bob": B})

    def test_missing_token_file_rejected_without_value(self):
        with self.assertRaises(ValueError) as cm:
            tokens.load_from_env({tokens.FILE_ENV: "/no/such/tokens.txt"})
        self.assertIn(tokens.FILE_ENV, str(cm.exception))

    def test_bad_token_file_content_rejected_without_value(self):
        # U569: 読み直しで形の誤りがあれば ValueError。エラーにトークンの値は入らない
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "tokens.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("alice=short-secret\n")
            with self.assertRaises(ValueError) as cm:
                tokens.load_from_env({tokens.FILE_ENV: path})
            self.assertNotIn("short-secret", str(cm.exception))

    def test_identify(self):
        table = {"alice": A, "bob": B}
        self.assertEqual(tokens.identify("Bearer " + A, table), "alice")
        self.assertEqual(tokens.identify("Bearer " + B, table), "bob")
        for bad in (None, "", "Bearer ", "Bearer nope", A, "Basic " + A, "bearer " + A):
            self.assertIsNone(tokens.identify(bad, table))


if __name__ == "__main__":
    unittest.main()
