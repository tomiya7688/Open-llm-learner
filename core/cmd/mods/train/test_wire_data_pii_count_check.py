# wire_data_pii_count_check の試験（unittest）。正常系（0 件で合格・1 件以上で問題あり）、境界（件数 0 と 1）、範囲外（負の件数）、必須キー欠落、型違い（bool・文字列・小数・None）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_pii_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["件数 0 の時に ok が True で problems が空になることを確かめる","件数 1 以上の時に ok が False で問題が一件になることを確かめる","負の件数の時に neo 側の ValueError になることを確かめる","必須キー（count）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_pii_count_check as wire


class TestWireDataPiiCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が 0 なら ok が True で problems が空の dict を返す
    def test_run_zero_count_passes(self):
        result = wire.run({"count": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 件数が 1 以上なら ok が False で問題が一件の dict を返す
    def test_run_positive_count_reports_problem(self):
        result = wire.run({"count": 3})
        self.assertEqual(result, {"ok": False, "problems": ["個人情報の疑いあり"]})

    # 境界: 件数がちょうど 1 の時も問題ありになる
    def test_run_count_one_is_problem(self):
        result = wire.run({"count": 1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 件数が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": -1})

    # 省略: params を省略すると空の dict とみなされ、count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0})

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_run_bool_count_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_wrong_type_count_raises_value_error(self):
        for bad in ("3", 1.5, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"count": 0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: True):
            out = wire.run({"count": 0})
        self.assertEqual(out, {"result": True})

    # 戻り値が dict の時はそのまま返し、二重に包まない
    def test_run_returns_dict_result_unwrapped(self):
        with mock.patch.object(wire, "_TARGET", lambda count: {"ok": True, "problems": []}):
            out = wire.run({"count": 0})
        self.assertEqual(out, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 2}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_pii_count_check_op")


if __name__ == "__main__":
    unittest.main()
