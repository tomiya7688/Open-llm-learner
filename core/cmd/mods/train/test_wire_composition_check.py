# wire_composition_check の試験（unittest）。正常系、範囲外（未知の文字・最後の層が不正・空入力）、必須キー欠落、型違い（int・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_composition_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い層構成が ok になることを確かめる","未知の文字が問題として一件以上入ることを確かめる","最後の層が G/A 以外なら問題になることを確かめる","空文字列は例外ではなく、空の層構成の問題になることを確かめる","必須キー（layers）が無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool・int・None・list）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_composition_check as wire


class TestWireCompositionCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可された文字で最後が G の層構成は ok になり、problems は空になる
    def test_run_returns_ok_for_valid_layers(self):
        result = wire.run({"layers": "M W G"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 最後の層が A でも ok になる
    def test_run_accepts_final_a(self):
        result = wire.run({"layers": "S A"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未知の文字（X）は問題として一件入り、ok は False になる
    def test_run_reports_unknown_char(self):
        result = wire.run({"layers": "M X G"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("未知の層の文字 X", result["problems"][0])

    # 範囲外: 最後の層が G でも A でもなければ問題になる
    def test_run_reports_invalid_final_layer(self):
        result = wire.run({"layers": "G M"})
        self.assertEqual(result["ok"], False)
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("最後の層 M", result["problems"][0])

    # 範囲外: 問題は見つかった順に全て返り、途中で止まらない
    def test_run_reports_all_problems(self):
        result = wire.run({"layers": "X M"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 範囲外: 空文字列は例外にせず、層が無い問題として返す
    def test_run_empty_string_reports_problem(self):
        result = wire.run({"layers": ""})
        self.assertEqual(result, {"ok": False, "problems": ["層構成が空です"]})

    # 範囲外: 空白だけの文字列も層が無いとして問題にする
    def test_run_whitespace_only_reports_problem(self):
        result = wire.run({"layers": "   "})
        self.assertEqual(result, {"ok": False, "problems": ["層構成が空です"]})

    # 余分なキーは無視され、layers だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"layers": "G", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（layers）が無い時は ValueError にする
    def test_run_missing_layers_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"layer": "M G"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1, None, ["M", "G"], 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"layers": bad})

    # bool は str ではないので、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"layers": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["M G"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda layers: True):
            result = wire.run({"layers": "G"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"layers": "X M"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_composition_check_op")


if __name__ == "__main__":
    unittest.main()
