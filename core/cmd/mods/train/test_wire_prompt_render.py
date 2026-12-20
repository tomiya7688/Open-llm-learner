"""wire_prompt_render（雛形の埋め込み配信 op）の単体試験。"""

import unittest

import wire_prompt_render
from wire_prompt_render import run


# {"責務": "wire_prompt_render の配信 op の正常系・境界・例外を検証する", "処理": "各試験メソッドが params を渡して run の戻り値または例外を確かめる", "引数": "なし（unittest が起動する）", "戻り値": "なし", "エラー": "期待と違えば unittest の失敗になる", "補足": "外部資源を使わない純粋な op の試験"}
class WirePromptRenderTest(unittest.TestCase):
    # {"責務": "op 名が契約どおりであることを確かめる", "処理": "OP_NAME の値を比べる", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "登録名の固定"}
    def test_op_name(self):
        self.assertEqual(wire_prompt_render.OP_NAME, "utility_prompt_render_op")

    # {"責務": "正常な入力で描画結果を prompt キーに入れて返すことを確かめる", "処理": "2つの欄を含む雛形と値で run を呼ぶ", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "正常系"}
    def test_renders_into_prompt_key(self):
        result = run({"template": "こんにちは、{name}さん。", "values": {"name": "太郎"}})
        self.assertEqual(result, {"prompt": "こんにちは、太郎さん。"})

    # {"責務": "戻り値が prompt だけを持つ dict であることを確かめる", "処理": "欄の無い雛形で run を呼び、キーの集合を比べる", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "契約の固定"}
    def test_result_has_only_prompt_key(self):
        result = run({"template": "固定の文", "values": {}})
        self.assertEqual(set(result.keys()), {"prompt"})
        self.assertEqual(result["prompt"], "固定の文")

    # {"責務": "波括弧のエスケープが描画結果に反映されることを確かめる", "処理": "{{ と }} を含む雛形で run を呼ぶ", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "エスケープの伝達"}
    def test_brace_escape_passes_through(self):
        result = run({"template": "{{x}} は {v}", "values": {"v": "値"}})
        self.assertEqual(result, {"prompt": "{x} は 値"})

    # {"責務": "値の中の波括弧が再展開されないことを確かめる", "処理": "値に欄の形の文字列を入れて run を呼ぶ", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "再帰展開の禁止"}
    def test_value_braces_not_expanded(self):
        result = run({"template": "[{a}]", "values": {"a": "{b}"}})
        self.assertEqual(result, {"prompt": "[{b}]"})

    # {"責務": "params を変更しないことを確かめる", "処理": "渡した dict のコピーと run 後の内容を比べる", "引数": "なし", "戻り値": "なし", "エラー": "不一致なら失敗", "補足": "副作用の無さ"}
    def test_params_not_mutated(self):
        params = {"template": "{a}", "values": {"a": "x"}}
        before = {"template": "{a}", "values": {"a": "x"}}
        run(params)
        self.assertEqual(params, before)

    # {"責務": "params が dict でなければ TypeError にすることを確かめる", "処理": "文字列と None を渡し TypeError を期待する", "引数": "なし", "戻り値": "なし", "エラー": "例外が出なければ失敗", "補足": "入口の型検査"}
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run("template")
        with self.assertRaises(TypeError):
            run(None)

    # {"責務": "template か values の欄が無ければ KeyError を伝えることを確かめる", "処理": "欄を抜いた params を渡し KeyError を期待する", "引数": "なし", "戻り値": "なし", "エラー": "例外が出なければ失敗", "補足": "必須欄の欠落"}
    def test_missing_keys_raise_key_error(self):
        with self.assertRaises(KeyError):
            run({"values": {}})
        with self.assertRaises(KeyError):
            run({"template": "{a}"})

    # {"責務": "雛形に対応しない欄があれば KeyError を伝えることを確かめる", "処理": "値に無い欄名を含む雛形で KeyError を期待する", "引数": "なし", "戻り値": "なし", "エラー": "例外が出なければ失敗", "補足": "描画側の例外の伝達"}
    def test_unknown_field_raises_key_error(self):
        with self.assertRaises(KeyError):
            run({"template": "{missing}", "values": {}})

    # {"責務": "型と書式の誤りを描画側の例外のまま伝えることを確かめる", "処理": "template の型違い・values の型違い・閉じていない { をそれぞれ渡す", "引数": "なし", "戻り値": "なし", "エラー": "期待の例外が出なければ失敗", "補足": "例外の種類の固定"}
    def test_render_errors_propagate_unchanged(self):
        with self.assertRaises(TypeError):
            run({"template": 1, "values": {}})
        with self.assertRaises(TypeError):
            run({"template": "{a}", "values": ["a"]})
        with self.assertRaises(ValueError):
            run({"template": "{a", "values": {"a": "x"}})


if __name__ == "__main__":
    unittest.main()
