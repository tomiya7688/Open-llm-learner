# wire_data_line_length_check の試験（unittest）。正常系（上限以下・上限超え）、境界（上限ちょうど）、範囲外（負の文字数・上限 0）、必須キー欠落、型違い（文字列・bool・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_line_length_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下の時に ok が True になることを確かめる","上限を超えた時に ok が False と問題の一覧になることを確かめる","上限ちょうどは問題なしになることを確かめる","負の文字数と上限 0 の時に neo 側の ValueError になることを確かめる","必須キー（length・limit）が無い時に ValueError になることを確かめる","型が違う時（文字列・bool・None・小数）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時に ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_line_length_check as wire


class TestWireDataLineLengthCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 文字数が上限より少なければ ok が True で problems は空になる
    def test_run_ok_when_length_below_limit(self):
        result = wire.run({"length": 10, "limit": 80})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 文字数が上限ちょうどなら問題なしになる
    def test_run_ok_when_length_equals_limit(self):
        result = wire.run({"length": 80, "limit": 80})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 文字数が上限を超えると ok が False になり、問題が一件入る
    def test_run_reports_problem_when_length_exceeds_limit(self):
        result = wire.run({"length": 81, "limit": 80})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["1 行の文字数が上限を超えています"])

    # 境界: 文字数 0 は問題なしになる
    def test_run_ok_when_length_zero(self):
        result = wire.run({"length": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 1 で文字数 2 は上限超えになる
    def test_run_limit_one_exceeded(self):
        result = wire.run({"length": 2, "limit": 1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 文字数が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": -1, "limit": 80})

    # 範囲外: 上限が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_limit_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": 5, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（length）が無い時は ValueError にする
    def test_run_missing_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 80})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": 5})

    # 型が違う時（文字列・bool・None・小数）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", True, None, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"length": bad, "limit": 80})
                with self.assertRaises(ValueError):
                    wire.run({"length": 10, "limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10, 80])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda length, limit: True):
            out = wire.run({"length": 1, "limit": 2})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"length": 90, "limit": 80}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、結果に影響しない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"length": 3, "limit": 80, "other": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_line_length_check_op")


if __name__ == "__main__":
    unittest.main()
