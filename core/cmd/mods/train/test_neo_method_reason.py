# neo_method_reason の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"手法の採用・不採用の一覧の作成、重複と空の名前、型の違い、理由の欠落を試験する"}}
import unittest

from neo_method_reason import method_reasons


class MethodReasonsTest(unittest.TestCase):
    # {"責務":{"MethodReasonsTest":"method_reasons の正常系と拒否系を試験する"}}

    # 試験名: 採用と不採用が、理由つきの文字列になる
    def test_adopted_and_rejected_lines(self):
        registry = [
            {"name": "LoRA", "adopted": True, "reason": "軽い"},
            {"name": "full", "adopted": False, "reason": "メモリ不足"},
        ]
        self.assertEqual(method_reasons(registry), ["LoRA: 採用", "full: 不採用（メモリ不足）"])

    # 試験名: 登録の順は保たれ、空の登録からは空の一覧になる
    def test_order_kept_and_empty_registry(self):
        registry = [
            {"name": "b", "adopted": False, "reason": "遅い"},
            {"name": "a", "adopted": True, "reason": ""},
        ]
        self.assertEqual(method_reasons(registry), ["b: 不採用（遅い）", "a: 採用"])
        self.assertEqual(method_reasons([]), [])

    # 試験名: 採用の手法では reason が表示されない
    def test_adopted_ignores_reason_text(self):
        registry = [{"name": "x", "adopted": True, "reason": "表示されない"}]
        self.assertEqual(method_reasons(registry), ["x: 採用"])

    # 試験名: name が重複すると ValueError になる
    def test_duplicate_name_raises_value_error(self):
        registry = [
            {"name": "x", "adopted": True, "reason": ""},
            {"name": "x", "adopted": False, "reason": "別"},
        ]
        with self.assertRaises(ValueError):
            method_reasons(registry)

    # 試験名: name が空、または空白のみだと ValueError になる
    def test_empty_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            method_reasons([{"name": "  ", "adopted": True, "reason": ""}])
        with self.assertRaises(ValueError):
            method_reasons([{"name": "", "adopted": True, "reason": ""}])

    # 試験名: 不採用なのに reason が空だと ValueError になる
    def test_rejected_without_reason_raises_value_error(self):
        with self.assertRaises(ValueError):
            method_reasons([{"name": "y", "adopted": False, "reason": ""}])

    # 試験名: 登録の型が違うと TypeError になる
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            method_reasons("not a list")
        with self.assertRaises(TypeError):
            method_reasons(["not a dict"])
        # 整数の 1 は bool の代わりに使えない
        with self.assertRaises(TypeError):
            method_reasons([{"name": "z", "adopted": 1, "reason": ""}])

    # 試験名: 必須項目が無いと ValueError になる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            method_reasons([{"name": "z", "adopted": True}])


if __name__ == "__main__":
    unittest.main()
