# wire_eval_report_name_check の試験（unittest）。正常系（問題なし）、問題あり（空・長すぎ）、境界（120 文字ちょうど・前後の空白）、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_report_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い名前で ok が True になることを確かめる","空や空白だけの名前で ok が False と「名前が空」の問題になることを確かめる","120 文字ちょうどは通り、121 文字は「120 文字を超える」の問題になることを確かめる","必須キー（name）が無い時と params 省略の時に ValueError になることを確かめる","name が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_eval_report_name_check as wire


class TestWireEvalReportNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・問題あり・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 普通の名前は ok が True で問題の一覧が空になる
    def test_run_accepts_normal_name(self):
        result = wire.run({"name": "第1回評価"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 問題あり: 空の名前は ok が False で「名前が空」の問題になる
    def test_run_empty_name_reports_problem(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["名前が空"]})

    # 境界: 空白だけの名前は前後の空白を除くと空なので「名前が空」になる
    def test_run_whitespace_only_name_is_empty(self):
        result = wire.run({"name": "   \t "})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["名前が空"])

    # 境界: 前後の空白は除いて数えるので、空白込みで 125 文字でも中身が 120 文字以下なら ok になる
    def test_run_strips_outer_spaces_before_length_check(self):
        name = " " * 3 + "a" * 120 + " " * 2
        result = wire.run({"name": name})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 中身がちょうど 120 文字なら通る
    def test_run_accepts_exactly_120_chars(self):
        result = wire.run({"name": "a" * 120})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 中身が 121 文字なら「120 文字を超える」の問題になる
    def test_run_reports_121_chars_as_too_long(self):
        result = wire.run({"name": "a" * 121})
        self.assertEqual(result, {"ok": False, "problems": ["名前が 120 文字を超える"]})

    # 範囲外: 名前が空でかつ長さの問題は無いので、問題は一件だけになる
    def test_run_empty_name_has_only_one_problem(self):
        result = wire.run({"name": ""})
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], b"abc", True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["name"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "x"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "   "}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_report_name_check_op")


if __name__ == "__main__":
    unittest.main()
