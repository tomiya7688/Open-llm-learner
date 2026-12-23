# wire_train_epoch_check の試験（unittest）。正常系（範囲内の値）、境界（0 と 10000）、範囲外（-1 と 10001）、必須キー欠落、型違い（文字列・小数・bool）、params の型違い（list・None）、非 dict の結果の包み、余分なキーの無視、params が変更されないこと、neo の結果との一致、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_epoch_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の epoch で ok が True になることを確かめる","0 と 10000 の境界が ok になることを確かめる","範囲外（-1 と 10001）で ok が False と問題の一覧になることを確かめる","epoch キーが無い時と params を省略した時に ValueError になることを確かめる","型が違う時（文字列・小数・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーが無視されることを確かめる","run が params を変更しないことを確かめる","run の結果が neo の結果と一致することを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_train_epoch_check as wire
from neo_train_epoch_check import neo_train_epoch_check


class TestWireTrainEpochCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の epoch なら ok が True で problems は空の一覧になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"epoch": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限の 0 は範囲内として ok になる
    def test_run_lower_bound_is_ok(self):
        self.assertEqual(wire.run({"epoch": 0}), {"ok": True, "problems": []})

    # 境界: 上限の 10000 は範囲内として ok になる
    def test_run_upper_bound_is_ok(self):
        self.assertEqual(wire.run({"epoch": 10000}), {"ok": True, "problems": []})

    # 範囲外: 下限より小さい -1 は ok が False で問題が一件になる
    def test_run_below_range_lists_problem(self):
        result = wire.run({"epoch": -1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 上限より大きい 10001 は ok が False で問題が一件になる
    def test_run_above_range_lists_problem(self):
        result = wire.run({"epoch": 10001})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、epoch が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（epoch）が無い時は ValueError にする
    def test_run_missing_epoch_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 5})

    # 型が違う時（文字列・小数）は ValueError にする
    def test_run_non_int_epoch_raises_value_error(self):
        for bad in ("5", 1.0, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"epoch": bad})

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_epoch_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"epoch": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([5])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda epoch: 7):
            out = wire.run({"epoch": 5})
        self.assertEqual(out, {"result": 7})

    # 余分なキーは無視され、neo には epoch だけが渡る
    def test_run_ignores_extra_keys(self):
        result = wire.run({"epoch": 3, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"epoch": 10001}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # run の結果は neo_train_epoch_check を直接呼んだ結果と一致する
    def test_run_matches_neo_result(self):
        for epoch in (0, 42, 10000, -3):
            with self.subTest(epoch=epoch):
                self.assertEqual(wire.run({"epoch": epoch}), neo_train_epoch_check(epoch))

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_epoch_check_op")


if __name__ == "__main__":
    unittest.main()
