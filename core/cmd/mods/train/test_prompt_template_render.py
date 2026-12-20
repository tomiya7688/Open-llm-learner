"""prompt_template_render.render_prompt_template の単体試験。"""

import unittest

from prompt_template_render import render_prompt_template


# {"責務": "render_prompt_template の正常系・境界・例外を検証する", "処理": "各試験メソッドが代表的な雛形と値を渡し、戻り値または例外を確かめる", "引数": "なし（unittest が起動する）", "戻り値": "なし", "エラー": "期待と違えば unittest の失敗になる", "補足": "外部資源を使わない純粋関数の試験"}
class PromptTemplateRenderTest(unittest.TestCase):
    # {"責務": "欄を値で置き換える基本動作を確かめる", "処理": "2つの欄を含む雛形を描画し結果を比べる", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "正常系"}
    def test_basic_substitution(self):
        self.assertEqual(
            render_prompt_template("こんにちは、{name}さん。{task}を始めます。",
                                  {"name": "太郎", "task": "学習"}),
            "こんにちは、太郎さん。学習を始めます。",
        )

    # {"責務": "同じ欄が複数あれば全て置き換えることを確かめる", "処理": "同名の欄を2回含む雛形を描画する", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "正常系"}
    def test_same_field_repeated(self):
        self.assertEqual(render_prompt_template("{a}-{a}-{a}", {"a": "x"}), "x-x-x")

    # {"責務": "値が無い雛形をそのまま返すことを確かめる", "処理": "欄の無い雛形と空の dict で描画する", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "境界"}
    def test_no_fields_returns_same_text(self):
        self.assertEqual(render_prompt_template("欄の無い文", {}), "欄の無い文")

    # {"責務": "空文字の雛形と空文字の値を扱えることを確かめる", "処理": "空の雛形と空の値を描画する", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "境界"}
    def test_empty_template_and_empty_value(self):
        self.assertEqual(render_prompt_template("", {}), "")
        self.assertEqual(render_prompt_template("[{x}]", {"x": ""}), "[]")

    # {"責務": "{{ と }} が波括弧1個になることを確かめる", "処理": "二重の波括弧を含む雛形を描画する", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "境界・エスケープ"}
    def test_escaped_braces_become_single_braces(self):
        self.assertEqual(
            render_prompt_template("{{x}} は {v}", {"v": "値"}),
            "{x} は 値",
        )

    # {"責務": "置換した値の中の波括弧を再展開しないことを確かめる", "処理": "値に {other} を含めて描画し、そのまま残るか見る", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "境界"}
    def test_value_braces_not_expanded(self):
        self.assertEqual(
            render_prompt_template("{a}", {"a": "{b}", "b": "NG"}),
            "{b}",
        )

    # {"責務": "値が無い欄で KeyError になることを確かめる", "処理": "dict に無い欄名を含む雛形を描画する", "引数": "なし", "戻り値": "なし", "エラー": "KeyError を期待する", "補足": "例外"}
    def test_missing_field_raises_key_error(self):
        with self.assertRaises(KeyError):
            render_prompt_template("{a}と{missing}", {"a": "x"})

    # {"責務": "template が str でなければ TypeError になることを確かめる", "処理": "None を雛形として渡す", "引数": "なし", "戻り値": "なし", "エラー": "TypeError を期待する", "補足": "例外"}
    def test_non_str_template_raises_type_error(self):
        with self.assertRaises(TypeError):
            render_prompt_template(None, {})  # type: ignore[arg-type]

    # {"責務": "値が str でなければ TypeError になることを確かめる", "処理": "整数の値を含む dict を渡す", "引数": "なし", "戻り値": "なし", "エラー": "TypeError を期待する", "補足": "例外"}
    def test_non_str_value_raises_type_error(self):
        with self.assertRaises(TypeError):
            render_prompt_template("{a}", {"a": 1})  # type: ignore[dict-item]

    # {"責務": "values が dict でなければ TypeError になることを確かめる", "処理": "list を values として渡す", "引数": "なし", "戻り値": "なし", "エラー": "TypeError を期待する", "補足": "例外"}
    def test_non_dict_values_raises_type_error(self):
        with self.assertRaises(TypeError):
            render_prompt_template("{a}", [("a", "x")])  # type: ignore[arg-type]

    # {"責務": "閉じていない { で ValueError になることを確かめる", "処理": "閉じ括弧の無い雛形を描画する", "引数": "なし", "戻り値": "なし", "エラー": "ValueError を期待する", "補足": "例外"}
    def test_unclosed_brace_raises_value_error(self):
        with self.assertRaises(ValueError):
            render_prompt_template("abc {a", {"a": "x"})

    # {"責務": "対応しない } で ValueError になることを確かめる", "処理": "単独の } を含む雛形を描画する", "引数": "なし", "戻り値": "なし", "エラー": "ValueError を期待する", "補足": "例外"}
    def test_stray_closing_brace_raises_value_error(self):
        with self.assertRaises(ValueError):
            render_prompt_template("abc } def", {})


if __name__ == "__main__":
    unittest.main()
