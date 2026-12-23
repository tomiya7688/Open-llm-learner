# wire_script_run_confirm_check の試験（unittest）。正常系（確認あり・確認なし）、必須キー欠落、型違い（bool 以外・bool と int の区別）、params の型違い（list・None・省略）、非 dict の結果の包み、余分なキーの無視、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_script_run_confirm_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["確認あり（True）で ok が True、problems が空になることを確かめる","確認なし（False）で ok が False、problems が「実行の確認がない」の一件になることを確かめる","confirmed が無い時に ValueError になることを確かめる","confirmed が bool 以外（文字列・整数・None・1）の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略時（空の dict）に confirmed が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーは無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_script_run_confirm_check as wire


class TestWireScriptRunConfirmCheck(unittest.TestCase):
    # {"責務":"run の正常系・異常系・境界と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 確認あり（True）なら ok が True、problems が空の dict を返す
    def test_run_confirmed_true_is_ok(self):
        result = wire.run({"confirmed": True})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 確認なし（False）なら ok が False、problems に「実行の確認がない」が入る
    def test_run_confirmed_false_reports_problem(self):
        result = wire.run({"confirmed": False})
        self.assertEqual(result, {"ok": False, "problems": ["実行の確認がない"]})

    # 境界: 余分なキーがあっても confirmed だけを読み、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"confirmed": True, "other": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 必須キー（confirmed）が無い時は ValueError にする
    def test_run_missing_confirmed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": True})

    # 省略: params を省略すると空の dict とみなされ、confirmed が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時は ValueError にする（bool 以外の文字列・整数・None・浮動小数）
    def test_run_non_bool_confirmed_raises_value_error(self):
        for bad in ("true", "はい", 1, 0, 1.0, None, ["x"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"confirmed": bad})

    # 境界: 整数の 1 は bool ではないので、型違いとして ValueError にする
    def test_run_int_one_is_not_bool(self):
        with self.assertRaises(ValueError):
            wire.run({"confirmed": 1})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"confirmed": True}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda confirmed: confirmed):
            out = wire.run({"confirmed": True})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"confirmed": False}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_script_run_confirm_check_op")


if __name__ == "__main__":
    unittest.main()
