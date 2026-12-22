# wire_eval_sample_count_check の試験（unittest）。正常系（件数が足りる・足りない）、境界（29・30・0）、範囲外（負の件数）、必須キー欠落、型違い（文字列・小数・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_sample_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["件数が 30 以上の時に ok が True で問題が空になることを確かめる","件数が 30 未満の時に ok が False で問題が一件になることを確かめる","境界（29・30・0）の判定を確かめる","件数が負の時に neo 側の ValueError になることを確かめる","必須キー（count）が無い時に ValueError になることを確かめる","型が違う時（文字列・小数・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_eval_sample_count_check as wire


class TestWireEvalSampleCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が 30 以上なら ok が True で problems が空の dict を返す
    def test_run_ok_when_count_is_enough(self):
        result = wire.run({"count": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が 30 未満なら ok が False で問題が一件になる
    def test_run_problem_when_count_is_small(self):
        result = wire.run({"count": 5})
        self.assertEqual(result, {"ok": False, "problems": ["評価件数が少ない"]})

    # 境界: 件数 30 は下限ちょうどなので ok が True になる
    def test_run_boundary_30_is_ok(self):
        self.assertEqual(wire.run({"count": 30}), {"ok": True, "problems": []})

    # 境界: 件数 29 は下限未満なので ok が False になる
    def test_run_boundary_29_is_not_ok(self):
        self.assertFalse(wire.run({"count": 29})["ok"])

    # 境界: 件数 0 は許され（0 以上）、件数が少ないとして ok が False になる
    def test_run_zero_count_is_not_ok(self):
        self.assertEqual(wire.run({"count": 0}), {"ok": False, "problems": ["評価件数が少ない"]})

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
            wire.run({"other": 30})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_non_int_count_raises_value_error(self):
        for bad in ("30", 30.0, None, [30]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # 型が違う時（bool）は整数ではないので ValueError にする
    def test_run_bool_count_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"count": 30}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: True):
            out = wire.run({"count": 30})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 12}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは関数の引数に無いので無視され、結果は count だけで決まる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"count": 30, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_sample_count_check_op")


if __name__ == "__main__":
    unittest.main()
