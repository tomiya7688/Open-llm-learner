# neo_plan_hash の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"キー順に依らない一致・内容の違いによる不一致・型の誤りを試験する"}}
import hashlib
import unittest

from neo_plan_hash import plan_fingerprint


class PlanFingerprintTest(unittest.TestCase):
    # {"責務":{"PlanFingerprintTest":"plan_fingerprint の一致・不一致と拒否する入力を試験する"}}

    # 試験名: キーの順序が違っても同じ内容なら同じ値になる
    def test_key_order_does_not_change_result(self):
        a = {"tier": "gpu_low", "layers": "MMMG", "mode": "idle"}
        b = {"mode": "idle", "layers": "MMMG", "tier": "gpu_low"}
        self.assertEqual(plan_fingerprint(a), plan_fingerprint(b))

    # 試験名: 戻り値は 64 文字の 16 進文字列で、仕様どおりの SHA-256 と一致する
    def test_matches_expected_sha256(self):
        plan = {"tier": "cpu_only"}
        text = '{"tier":"cpu_only"}'
        expected = hashlib.sha256(text.encode("utf-8")).hexdigest()
        self.assertEqual(plan_fingerprint(plan), expected)
        self.assertEqual(len(expected), 64)

    # 試験名: 値が違えば別の値になる
    def test_different_values_give_different_fingerprints(self):
        self.assertNotEqual(plan_fingerprint({"tier": "gpu_low"}), plan_fingerprint({"tier": "gpu_mid"}))

    # 試験名: 日本語のキーや値もそのまま UTF-8 でハッシュされる
    def test_japanese_text_is_hashed_as_utf8(self):
        plan = {"名前": "計画"}
        text = '{"名前":"計画"}'
        self.assertEqual(plan_fingerprint(plan), hashlib.sha256(text.encode("utf-8")).hexdigest())

    # 試験名: 辞書以外は TypeError になる
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            plan_fingerprint(["tier"])
        with self.assertRaises(TypeError):
            plan_fingerprint("tier")

    # 試験名: JSON にできない値は TypeError になる
    def test_non_json_value_raises_type_error(self):
        with self.assertRaises(TypeError):
            plan_fingerprint({"x": object()})


if __name__ == "__main__":
    unittest.main()
