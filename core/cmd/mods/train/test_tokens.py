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


class TokenExpiryTest(unittest.TestCase):
    # {"責務":{"TokenExpiryTest":"トークンの期限（U560）の形式・境界・不正な形式の拒否を確かめる"},"引数":{},"戻り値":{},"副作用":{}}
    def test_parse_expiry_per_user_and_without(self):
        table, expiry = tokens.parse_tokens_ex(f"alice={A}@exp:2030-01-02T03:04:05Z\nbob={B}")
        self.assertEqual(table, {"alice": A, "bob": B})  # 期限の印はトークンの値に含まれない
        self.assertEqual(expiry, {"alice": "2030-01-02T03:04:05Z"})
        self.assertEqual(tokens.parse_tokens(f"alice={A}@exp:2030-01-02T03:04:05Z"), {"alice": A})

    def test_bad_expiry_rejected_without_value(self):
        for bad in ("2030-01-02", "2030-01-02T03:04:05", "2030-02-30T00:00:00Z", "2030-13-01T00:00:00Z",
                    "2030-01-02T25:00:00Z", "", "tomorrow", "2030-01-02T03:04:05+09:00"):
            with self.assertRaises(ValueError) as cm:
                tokens.parse_tokens_ex(f"alice={A}@exp:{bad}")
            self.assertNotIn(A, str(cm.exception))

    def test_short_token_with_expiry_still_rejected(self):
        with self.assertRaises(ValueError):
            tokens.parse_tokens_ex("alice=short@exp:2030-01-02T03:04:05Z")

    def test_boundary_time_is_expired(self):
        exp = {"alice": "2030-01-02T03:04:05Z"}
        self.assertFalse(tokens.is_expired("alice", exp, "2030-01-02T03:04:04Z"))
        self.assertTrue(tokens.is_expired("alice", exp, "2030-01-02T03:04:05Z"))  # ちょうどの時刻は期限切れ
        self.assertTrue(tokens.is_expired("alice", exp, "2031-01-01T00:00:00Z"))
        self.assertFalse(tokens.is_expired("bob", exp, "2099-01-01T00:00:00Z"))  # 期限なしは無期限
        self.assertFalse(tokens.is_expired("alice", None, "2099-01-01T00:00:00Z"))

    def test_load_with_expiry_from_env_and_default_never_expires(self):
        env = {"OLL_SERVE_TOKENS": f"alice={A}@exp:2030-01-02T03:04:05Z", "OLL_SERVE_TOKEN": B}
        table, expiry = tokens.load_with_expiry(env)
        self.assertEqual(table, {"alice": A, "default": B})
        self.assertEqual(expiry, {"alice": "2030-01-02T03:04:05Z"})
        self.assertEqual(tokens.load_from_env(env), table)


if __name__ == "__main__":
    unittest.main()
