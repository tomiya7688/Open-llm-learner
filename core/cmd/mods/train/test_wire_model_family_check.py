# wire_model_family_check の試験（unittest）。正常系（既知の系統）、範囲外（未知の系統）、必須キー欠落、型違い（str 以外・bool を含む）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_model_family_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["既知の系統（transformer・gru・ngram・hybrid）で ok が True と problems の空を返すことを確かめる","未知の系統で ok が False と一件の problems を返すことを確かめる","大文字や前後の空白は未知として扱われることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","name が str でない時（数値・bool・None・list）に ValueError になることを確かめる","params を省略すると name が無いので ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_model_family_check as wire


class TestWireModelFamilyCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 既知の系統（transformer）は ok が True で problems が空の dict を返す
    def test_run_known_family_transformer_is_ok(self):
        result = wire.run({"name": "transformer"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 既知の系統は gru・ngram・hybrid も同じく ok になる
    def test_run_all_known_families_are_ok(self):
        for name in ("gru", "ngram", "hybrid"):
            with self.subTest(name=name):
                self.assertEqual(wire.run({"name": name}), {"ok": True, "problems": []})

    # 範囲外: 未知の系統は ok が False で、問題を一件だけ含む
    def test_run_unknown_family_reports_one_problem(self):
        result = wire.run({"name": "lstm"})
        self.assertEqual(result, {"ok": False, "problems": ["未知の系統"]})

    # 範囲外: 大文字の系統名は完全一致しないので未知として返す
    def test_run_uppercase_name_is_unknown(self):
        result = wire.run({"name": "GRU"})
        self.assertFalse(result["ok"])

    # 範囲外: 前後に空白がある系統名は未知として返す
    def test_run_name_with_spaces_is_unknown(self):
        result = wire.run({"name": " gru "})
        self.assertFalse(result["ok"])

    # 境界: 空文字の系統名は未知として返す（例外にはしない）
    def test_run_empty_name_is_unknown(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["未知の系統"]})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "gru"})

    # 型が違う時（name が str でない）は neo 側の TypeError ではなく ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["gru"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool は str ではない）は ValueError にする
    def test_run_bool_name_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["gru"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "gru"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "lstm"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_model_family_check_op")


if __name__ == "__main__":
    unittest.main()
