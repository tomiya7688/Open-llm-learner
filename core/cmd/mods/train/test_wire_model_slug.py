"""wire_model_slug の配信 op を直接呼び、入出力と不正入力の扱いを確かめる試験。"""

import unittest

import wire_model_slug


# {"責務": "配信 op wire_model_slug の入出力と例外を検査する", "処理": "正常系（既定の上限・指定の上限・名前の固定）と異常系（型・必須・範囲の不正）を unittest で確かめる", "引数": "なし（unittest が実行する）", "戻り値": "なし", "エラー": "検査が失敗すると unittest が失敗として報告する", "補足": "op は run 関数を直接呼ぶ。OPS への登録は試験の対象外"}
class WireModelSlugTest(unittest.TestCase):
    # OP_NAME が仕様どおりの名前であることを確かめる。
    def test_op_name(self):
        self.assertEqual(wire_model_slug.OP_NAME, "utility_model_slug_op")

    # 英数字だけの名前はそのまま返ることを確かめる。
    def test_plain_name_unchanged(self):
        self.assertEqual(wire_model_slug.run({"name": "model1"}), {"slug": "model1"})

    # 許可されない文字の連続が - 1 個になることを確かめる。
    def test_unsafe_runs_become_single_dash(self):
        self.assertEqual(
            wire_model_slug.run({"name": "my model/v2 (final)"}),
            {"slug": "my-model-v2-final"},
        )

    # 英大文字は小文字化されず、許可されない文字として - に置き換わることを確かめる。
    def test_uppercase_is_not_lowercased(self):
        self.assertEqual(wire_model_slug.run({"name": "My"}), {"slug": "y"})

    # 前後の許可されない文字が除かれることを確かめる。
    def test_strip_edges(self):
        self.assertEqual(wire_model_slug.run({"name": "  -abc_def-  "}), {"slug": "abc_def"})

    # max_length を省略した時は既定の 64 字で切られることを確かめる。
    def test_default_max_length_is_64(self):
        result = wire_model_slug.run({"name": "a" * 100})
        self.assertEqual(result, {"slug": "a" * 64})

    # max_length を指定した時は、その長さで切られ末尾の - が除かれることを確かめる。
    def test_explicit_max_length_and_trailing_dash_removed(self):
        # "ab-cd" を 3 字で切ると "ab-" になり、末尾の - が除かれて "ab" になる。
        self.assertEqual(
            wire_model_slug.run({"name": "ab cd", "max_length": 3}),
            {"slug": "ab"},
        )

    # 変換後に何も残らない名前は ValueError になることを確かめる。
    def test_empty_after_conversion_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_model_slug.run({"name": "!!!"})

    # name が文字列でなければ TypeError になることを確かめる。
    def test_non_str_name_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_model_slug.run({"name": 123})

    # max_length が bool や不正な値のとき、TypeError と ValueError を使い分けることを確かめる。
    def test_invalid_max_length(self):
        with self.assertRaises(TypeError):
            wire_model_slug.run({"name": "abc", "max_length": True})
        with self.assertRaises(ValueError):
            wire_model_slug.run({"name": "abc", "max_length": 0})

    # params が dict でない時は TypeError、name が無い時は ValueError になることを確かめる。
    def test_params_shape_errors(self):
        with self.assertRaises(TypeError):
            wire_model_slug.run(["name", "abc"])
        with self.assertRaises(ValueError):
            wire_model_slug.run({"max_length": 10})


if __name__ == "__main__":
    unittest.main()
