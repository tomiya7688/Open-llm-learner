# wire_eval_metric_name_check の試験（unittest）。許可された指標の正常系、未知・大文字小文字違い・空白付きの不一致、必須キー欠落、型違い、params の型違い（list・None）、省略時の挙動、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_metric_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可された指標（loss・perplexity・accuracy）が ok になることを確かめる","未知の指標・大文字小文字違い・前後に空白がある指標が ok にならないことを確かめる","name が無い時に ValueError になることを確かめる","name が str でない時（int・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると name が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーは無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_eval_metric_name_check as wire


class TestWireEvalMetricNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・不一致・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可された指標は ok が True で problems が空になる
    def test_run_allowed_metric_is_ok(self):
        for name in ("loss", "perplexity", "accuracy"):
            with self.subTest(name=name):
                result = wire.run({"name": name})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 許可リストに無い指標は未知の指標として ok が False になる
    def test_run_unknown_metric_is_not_ok(self):
        result = wire.run({"name": "f1"})
        self.assertEqual(result, {"ok": False, "problems": ["未知の指標"]})

    # 境界: 大文字小文字の違いは正規化せず、不一致として扱う
    def test_run_case_mismatch_is_not_ok(self):
        result = wire.run({"name": "Loss"})
        self.assertEqual(result, {"ok": False, "problems": ["未知の指標"]})

    # 境界: 前後に空白がある指標も正規化せず、不一致として扱う
    def test_run_whitespace_mismatch_is_not_ok(self):
        for bad in (" loss", "loss ", " loss "):
            with self.subTest(bad=bad):
                result = wire.run({"name": bad})
                self.assertFalse(result["ok"])

    # 空文字は許可リストに無いので不一致として扱う
    def test_run_empty_name_is_not_ok(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["未知の指標"]})

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "loss"})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, None, ["loss"], 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # bool は str ではないので型違いとして ValueError にする
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["loss"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "loss"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "perplexity"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、name だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"name": "accuracy", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_metric_name_check_op")


if __name__ == "__main__":
    unittest.main()
