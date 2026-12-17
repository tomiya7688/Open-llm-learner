# neo_method_registry の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。
# 判断: 試験は同じフォルダの neo_method_registry を import する（python3 -m unittest をこのフォルダで実行する前提）

import unittest

from neo_method_registry import register_method


# {"責務":{"TestRegisterMethod":"register_method の正常・不正・空の入力を確かめる"},
#  "処理":["新しい手法を追加した新しい辞書が返ることを確かめる","引数の登録簿と spec が変わらないことを確かめる","必須項目の欠け・型違い・重複で例外が出ることを確かめる","空の登録簿に追加できることを確かめる"],
#  "フィールド":{},
#  "補足":["unittest.TestCase を継承する"]}
class TestRegisterMethod(unittest.TestCase):

    # 正常: 新しい辞書に手法が加わり、既存の項目は残る
    def test_adds_method_to_new_registry(self):
        registry = {"a": {"id": "a", "kind": "k", "resource": "cpu", "verified": True}}
        spec = {"id": "b", "kind": "k2", "resource": "gpu", "verified": False}
        result = register_method(registry, spec)
        self.assertEqual(set(result.keys()), {"a", "b"})
        self.assertEqual(result["b"]["kind"], "k2")
        self.assertIsNot(result, registry)

    # 引数の registry と spec は書き換えない
    def test_does_not_mutate_inputs(self):
        registry = {}
        spec = {"id": "x", "kind": "k", "resource": "cpu", "verified": True, "note": "n"}
        result = register_method(registry, spec)
        self.assertEqual(registry, {})
        self.assertEqual(spec["id"], "x")
        result["x"]["note"] = "changed"
        self.assertEqual(spec["note"], "n")

    # 空の登録簿に追加できる
    def test_empty_registry(self):
        result = register_method({}, {"id": "a", "kind": "k", "resource": "r", "verified": False})
        self.assertEqual(list(result.keys()), ["a"])

    # 必須項目が欠けていれば ValueError
    def test_missing_required_key_raises_value_error(self):
        full = {"id": "a", "kind": "k", "resource": "r", "verified": True}
        for key in ("id", "kind", "resource", "verified"):
            spec = dict(full)
            del spec[key]
            with self.assertRaises(ValueError):
                register_method({}, spec)

    # 空の id は ValueError
    def test_empty_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            register_method({}, {"id": "", "kind": "k", "resource": "r", "verified": True})

    # 同じ id が既にあれば ValueError
    def test_duplicate_id_raises_value_error(self):
        registry = {"a": {"id": "a", "kind": "k", "resource": "r", "verified": True}}
        with self.assertRaises(ValueError):
            register_method(registry, {"id": "a", "kind": "k2", "resource": "r", "verified": False})

    # 必須項目の型違いは TypeError
    def test_wrong_field_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            register_method({}, {"id": 1, "kind": "k", "resource": "r", "verified": True})
        with self.assertRaises(TypeError):
            register_method({}, {"id": "a", "kind": None, "resource": "r", "verified": True})
        with self.assertRaises(TypeError):
            register_method({}, {"id": "a", "kind": "k", "resource": 0, "verified": True})
        with self.assertRaises(TypeError):
            register_method({}, {"id": "a", "kind": "k", "resource": "r", "verified": "yes"})

    # registry と spec が dict でなければ TypeError
    def test_non_dict_arguments_raise_type_error(self):
        with self.assertRaises(TypeError):
            register_method([], {"id": "a", "kind": "k", "resource": "r", "verified": True})
        with self.assertRaises(TypeError):
            register_method({}, None)


if __name__ == "__main__":
    unittest.main()
