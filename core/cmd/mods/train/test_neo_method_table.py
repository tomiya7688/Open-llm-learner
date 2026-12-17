# neo_method_table の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_method_registry import register_method
from neo_method_table import method_rows


# 試験用の登録簿を作る。検証済みの手法と未検証の手法を 1 つずつ、わざと逆順に登録する。
def _registry():
    registry = {}
    registry = register_method(registry, {"id": "b_method", "kind": "offload", "resource": "gpu", "verified": False})
    registry = register_method(registry, {"id": "a_method", "kind": "resume", "resource": "cpu", "verified": True})
    return registry


# {"責務":{"MethodRowsTest":"method_rows の行の内容と並び、空と不正な登録簿の扱いを確かめる"},
#  "処理":["登録簿から id 順の行が出て、既定の組み合わせの判定が正しいことを確かめる","空の登録簿で空の配列が返ることを確かめる","型違いや必須キーの欠けが例外になることを確かめる"]}
class MethodRowsTest(unittest.TestCase):
    # 正常: id の昇順に並び、検証済みだけが既定になる
    def test_rows_are_sorted_by_id_and_gated(self):
        rows = method_rows(_registry())
        self.assertEqual(
            rows,
            [
                {"id": "a_method", "kind": "resume", "verified": True, "default": True},
                {"id": "b_method", "kind": "offload", "verified": False, "default": False},
            ],
        )

    # 正常: 引数の登録簿は変わらない
    def test_registry_is_not_mutated(self):
        registry = _registry()
        before = dict(registry)
        method_rows(registry)
        self.assertEqual(registry, before)

    # 空: 登録簿が空なら空の配列
    def test_empty_registry_gives_empty_list(self):
        self.assertEqual(method_rows({}), [])

    # 不正: 登録簿が辞書でなければ TypeError
    def test_registry_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            method_rows([])

    # 不正: 手法の id が文字列でなければ TypeError
    def test_non_str_id_raises_type_error(self):
        with self.assertRaises(TypeError):
            method_rows({1: {"id": 1, "kind": "k", "verified": True}})

    # 不正: 手法の仕様が辞書でなければ TypeError
    def test_spec_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            method_rows({"x": "text"})

    # 不正: 仕様に kind が無ければ ValueError
    def test_missing_kind_raises_value_error(self):
        with self.assertRaises(ValueError):
            method_rows({"x": {"id": "x", "verified": True}})

    # 不正: verified が bool でなければ TypeError（1 を真とみなさない）
    def test_verified_not_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            method_rows({"x": {"id": "x", "kind": "k", "verified": 1}})


if __name__ == "__main__":
    unittest.main()
