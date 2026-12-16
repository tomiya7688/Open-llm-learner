# 書式のひな形と記録の表の三つの op（U4111・U4112）の試験。
# 各 op の正しい入力の結果、不正入力で trainer.InputError になること、LEARN_OPS と OPS の両方に名前があることを確かめる。
# {"責務":{"test_assist_ops7_r14":"三つの op を部品の関数の結果と、学習の要求の許可リスト（LEARN_OPS）と登録（OPS）の両方で確かめる"},
#  "処理":["各 op を正しい要求で呼び、結果の値を確かめる","各 op に不正入力を一件ずつ渡し、trainer.InputError になることを確かめる","LEARN_OPS と OPS の名前の一致を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops7  # noqa: E402
import records_table  # noqa: E402
import serve_main  # noqa: E402
import templates  # noqa: E402
import trainer  # noqa: E402

# 第十四陣の三つの op の名前
NAMES = ("utility_template_render", "utility_template_names", "utility_records_table")

# 正常系の要求（op の名前 → 要求）
NORMAL = {
    "utility_template_render": {"name": "議事録", "values": {"日付": "1月5日", "件名": "会議", "出席者": "A", "決定事項": "決定", "次回予定": "未定"}},
    "utility_template_names": {},
    "utility_records_table": {"records": [{"name": "a|b", "n": 1}, {"name": "c"}], "columns": ["name", "n"], "format": "markdown"},
}

# 不正入力（op の名前 → 誤った要求）。どれも trainer.InputError になる
BAD = {
    "utility_template_render": {"name": "未知", "values": {}},
    "utility_records_table": {"records": [{"name": "a"}], "columns": ["name"], "format": "html"},
}


class AssistOps7Test(unittest.TestCase):

    # {"責務":{"test_template_render":"ひな形の差し込みが templates.render と同じ文字列を返し、型違いと欠けた語を拒否することを確かめる"},
    #  "処理":["正しい要求で呼び、templates.render の結果と同じであることを見る","name の型違い、values の欠け、未知の名前を渡し trainer.InputError を見る"],
    #  "引数":{},"戻り値":{},"副作用":{}}
    def test_template_render(self):
        got = assist_ops7.OPS["utility_template_render"](NORMAL["utility_template_render"])
        self.assertEqual(got, templates.render("議事録", NORMAL["utility_template_render"]["values"]))
        self.assertIn("件名：会議", got)
        with self.assertRaises(trainer.InputError):
            assist_ops7.utility_template_render_op({"name": 1, "values": {}})
        with self.assertRaises(trainer.InputError):
            assist_ops7.utility_template_render_op({"name": "議事録", "values": {"件名": "x"}})
        with self.assertRaises(trainer.InputError):
            assist_ops7.utility_template_render_op({"name": "議事録", "values": []})
        with self.assertRaises(trainer.InputError):
            assist_ops7.utility_template_render_op(BAD["utility_template_render"])

    # {"責務":{"test_template_names":"ひな形の名前の一覧が templates.list_names と同じで、要求の中身に左右されないことを確かめる"},
    #  "処理":["空の要求で呼び、list_names の結果と比べる","余分な項目があっても同じ結果になることを見る"],
    #  "引数":{},"戻り値":{},"副作用":{}}
    def test_template_names(self):
        got = assist_ops7.utility_template_names_op({})
        self.assertEqual(got, templates.list_names())
        # 固定値（test_utility_r14.js の TEMPLATE_NAMES_FIXED と同じ並び）と一致することも確かめる
        self.assertEqual(got, ["議事録", "報告書", "お礼状", "保護者への連絡", "案内文", "依頼状", "思い出の文", "手紙", "報告の文"])
        self.assertEqual(assist_ops7.utility_template_names_op({"x": 1}), got)

    # {"責務":{"test_records_table":"Markdown と CSV の表の文字列が records_table の結果と同じで、形の誤りを拒否することを確かめる"},
    #  "処理":["Markdown と CSV の正しい要求で呼び、records_table の結果と比べる","records の型違い、各件が辞書でない、列の重複、未知の format を渡し trainer.InputError を見る"],
    #  "引数":{},"戻り値":{},"副作用":{}}
    def test_records_table(self):
        req = NORMAL["utility_records_table"]
        md = assist_ops7.OPS["utility_records_table"](req)
        self.assertEqual(md, records_table.to_markdown(req["records"], req["columns"]))
        self.assertIn("a\\|b", md)  # パイプは表の区切りとして見えないようにする
        csv_req = dict(req, format="csv")
        self.assertEqual(assist_ops7.OPS["utility_records_table"](csv_req), records_table.to_csv(req["records"], req["columns"]))
        bad_cases = [
            dict(req, records="x"),
            dict(req, records=["x"]),
            dict(req, columns=["name", "name"]),
            dict(req, columns=[1]),
            BAD["utility_records_table"],
        ]
        for bad in bad_cases:
            with self.assertRaises(trainer.InputError, msg=str(bad)):
                assist_ops7.utility_records_table_op(bad)

    # {"責務":{"test_registered_in_learn_ops_and_ops":"三つの名前が学習の許可リスト（LEARN_OPS）と登録（OPS）の両方にあり、関数が呼べることを確かめる"},
    #  "処理":["三つの名前が LEARN_OPS にあるかを見る","OPS の名前に三つがあり、関数が呼べることを見る"],
    #  "引数":{},"戻り値":{},"副作用":{}}
    def test_registered_in_learn_ops_and_ops(self):
        for name in NAMES:
            self.assertIn(name, serve_main.LEARN_OPS, name)
            self.assertIn(name, assist_ops7.OPS, name)
            self.assertTrue(callable(assist_ops7.OPS[name]))
        self.assertEqual(len(serve_main.LEARN_OPS), len(set(serve_main.LEARN_OPS)))


if __name__ == "__main__":
    unittest.main()
