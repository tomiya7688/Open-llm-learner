"""make_unique_name の単体試験。

設計書: docs/design/user-utilities-18.md の R33 節。
"""

import unittest

from unique_name_suffix import make_unique_name


# {"責務": "make_unique_name の正常系と異常系を単体試験で確かめる", "処理": "既存に無い、連番が付く、連番が飛ぶ、入力が変わらない、異常入力の各場合を検査する", "引数": "なし（unittest が起動する）", "戻り値": "なし", "エラー": "検査が失敗すると unittest が報告する", "補足": "試験は標準ライブラリの unittest のみで書く"}
class MakeUniqueNameTest(unittest.TestCase):
    # 既存に base が無ければ base をそのまま返すことを確かめる。
    def test_returns_base_when_not_existing(self):
        self.assertEqual(make_unique_name("model", set()), "model")

    # 既存に base だけが有る時は (2) を付けることを確かめる。
    def test_adds_two_when_only_base_exists(self):
        self.assertEqual(make_unique_name("model", {"model"}), "model (2)")

    # base と (2) が有る時は (3) を付けることを確かめる。
    def test_adds_three_when_base_and_two_exist(self):
        self.assertEqual(make_unique_name("model", {"model", "model (2)"}), "model (3)")

    # 連番が飛んでいても、前から空いている番号を使うことを確かめる。
    def test_fills_gap_in_sequence(self):
        self.assertEqual(make_unique_name("a", {"a", "a (3)"}), "a (2)")

    # 既存に無い名前が他に有っても、base 自体は使えることを確かめる。
    def test_unrelated_existing_names_do_not_block(self):
        self.assertEqual(make_unique_name("run", {"run (2)", "other"}), "run")

    # existing の内容が変わらないことを確かめる。
    def test_existing_is_not_modified(self):
        existing = {"x", "x (2)"}
        before = set(existing)
        make_unique_name("x", existing)
        self.assertEqual(existing, before)

    # 空の base は ValueError になることを確かめる。
    def test_empty_base_raises_value_error(self):
        with self.assertRaises(ValueError):
            make_unique_name("", set())

    # base の型違いは TypeError になることを確かめる。
    def test_non_str_base_raises_type_error(self):
        with self.assertRaises(TypeError):
            make_unique_name(10, set())

    # existing が set 以外（list）の時は TypeError になることを確かめる。
    def test_non_set_existing_raises_type_error(self):
        with self.assertRaises(TypeError):
            make_unique_name("a", ["a"])

    # existing の要素が str 以外の時は TypeError になることを確かめる。
    def test_non_str_item_raises_type_error(self):
        with self.assertRaises(TypeError):
            make_unique_name("a", {"a", 2})

    # frozenset も受け付けることを確かめる。
    def test_frozenset_is_accepted(self):
        self.assertEqual(make_unique_name("a", frozenset({"a"})), "a (2)")


if __name__ == "__main__":
    unittest.main()
