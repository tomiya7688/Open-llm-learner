# wire_registry_check の試験（unittest）。正常系（問題なし・問題あり）、境界（空の登録一覧）、要素の不備（dict でない・name・adopted）、必須キー欠落、型違い（registry が list でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_registry_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い登録一覧で ok が True になることを確かめる","空の登録一覧が ok になることを確かめる","要素が dict でない時に problems へ記録されることを確かめる","name が無い・空・str でない時に problems へ記録されることを確かめる","adopted が無い・bool でない時に problems へ記録されることを確かめる","必須キー（registry）が無い時に ValueError になることを確かめる","registry が list でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_registry_check as wire


class TestWireRegistryCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 要素が全て正しければ ok が True で problems が空の dict を返す
    def test_run_returns_ok_for_valid_registry(self):
        result = wire.run({"registry": [{"name": "a", "adopted": True}]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 登録一覧が空の時は問題が無いとして ok が True になる
    def test_run_empty_registry_is_ok(self):
        result = wire.run({"registry": []})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 要素が dict でなければ、型名を添えた問題を一件記録する
    def test_run_records_non_dict_item(self):
        result = wire.run({"registry": ["x"]})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["要素0: dict ではありません（str）"])

    # 範囲外: name が無い・str でない・空白だけの時は、それぞれ問題として記録する
    def test_run_records_bad_name(self):
        result = wire.run({"registry": [
            {"adopted": True},
            {"name": 1, "adopted": True},
            {"name": "  ", "adopted": True},
        ]})
        self.assertEqual(result["problems"], [
            "要素0: name がありません",
            "要素1: name が str ではありません",
            "要素2: name が空です",
        ])

    # 範囲外: adopted が無い・bool でない時は、それぞれ問題として記録する
    def test_run_records_bad_adopted(self):
        result = wire.run({"registry": [
            {"name": "a"},
            {"name": "b", "adopted": "yes"},
        ]})
        self.assertEqual(result["problems"], [
            "要素0: adopted がありません",
            "要素1: adopted が bool ではありません",
        ])

    # 範囲外: 問題が複数あっても例外にせず、要素の順序どおりに記録する
    def test_run_keeps_order_of_multiple_problems(self):
        result = wire.run({"registry": [1, {"name": "ok", "adopted": False}, {}]})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], [
            "要素0: dict ではありません（int）",
            "要素2: name がありません",
            "要素2: adopted がありません",
        ])

    # 省略: params を省略すると空の dict とみなされ、registry が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（registry）が無い時は ValueError にする
    def test_run_missing_registry_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": []})

    # 型が違う時（registry が list でない）は ValueError にする
    def test_run_non_list_registry_raises_value_error(self):
        for bad in ({"name": "a"}, "abc", None, ("a",)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"registry": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"name": "a", "adopted": True}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（check_registry の代わりに差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda registry: [registry]):
            out = wire.run({"registry": [{"name": "a", "adopted": True}]})
        self.assertEqual(out, {"result": [[{"name": "a", "adopted": True}]]})

    # run は params を変更しない（問題のある登録を渡しても中身が変わらない）
    def test_run_does_not_modify_params(self):
        params = {"registry": [{"name": "", "adopted": "x"}, 3]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_registry_check_op")


if __name__ == "__main__":
    unittest.main()
