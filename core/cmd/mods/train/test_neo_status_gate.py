# neo_status_gate の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"検証状態による既定の組み合わせ判定、欠けたキー、型違い、空の id を試験する"}}
import unittest

from neo_status_gate import gate_default


class GateDefaultTest(unittest.TestCase):
    # {"責務":{"GateDefaultTest":"gate_default の判定結果と拒否する入力を試験する"}}

    # 試験名: 検証済みの手法は許可され、理由に「検証済み」を含む
    def test_verified_method_is_allowed(self):
        result = gate_default({"id": "photon", "verified": True})
        self.assertIs(result["allowed"], True)
        self.assertIn("検証済み", result["reason"])

    # 試験名: 未検証の手法は許可されず、理由に定型の句を含む
    def test_unverified_method_is_not_allowed(self):
        result = gate_default({"id": "photon", "verified": False})
        self.assertIs(result["allowed"], False)
        self.assertIn("未検証のため既定の組み合わせに入れない", result["reason"])

    # 試験名: 戻り値はちょうど allowed と reason の 2 キーを持つ
    def test_result_has_only_allowed_and_reason(self):
        result = gate_default({"id": "a", "verified": True})
        self.assertEqual(set(result.keys()), {"allowed", "reason"})

    # 試験名: 余分なキーがあっても判定に影響しない
    def test_extra_keys_are_ignored(self):
        result = gate_default({"id": "a", "verified": False, "note": "x"})
        self.assertIs(result["allowed"], False)

    # 試験名: 必須キーが欠けると ValueError になる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            gate_default({"id": "a"})
        with self.assertRaises(ValueError):
            gate_default({"verified": True})
        with self.assertRaises(ValueError):
            gate_default({})

    # 試験名: 空の id は ValueError になる
    def test_empty_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            gate_default({"id": "", "verified": True})

    # 試験名: id が文字列でないと TypeError になる
    def test_non_string_id_raises_type_error(self):
        for bad in [None, 1, ["a"]]:
            with self.subTest(id=bad):
                with self.assertRaises(TypeError):
                    gate_default({"id": bad, "verified": True})

    # 試験名: verified が bool でないと TypeError になる（1 や 0 は受け付けない）
    def test_non_bool_verified_raises_type_error(self):
        for bad in [1, 0, "True", None]:
            with self.subTest(verified=bad):
                with self.assertRaises(TypeError):
                    gate_default({"id": "a", "verified": bad})

    # 試験名: 辞書でない入力は TypeError になる
    def test_non_dict_raises_type_error(self):
        for bad in [None, [], "a", 1]:
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    gate_default(bad)

    # 試験名: 入力の辞書は変更されない
    def test_input_is_not_modified(self):
        method = {"id": "a", "verified": True}
        gate_default(method)
        self.assertEqual(method, {"id": "a", "verified": True})


if __name__ == "__main__":
    unittest.main()
