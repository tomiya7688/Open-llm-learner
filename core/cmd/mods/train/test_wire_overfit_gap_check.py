# wire_overfit_gap_check の試験（unittest）。正常系（過学習なし・過学習の疑い）、境界（差がちょうど 0.5）、int の受け入れ、必須キー欠落、型違い（bool・文字列）、有限でない値、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_overfit_gap_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["差が小さい時に ok が True で problems が空になることを確かめる","差が 0.5 以上の時に「過学習の疑い」が入ることを確かめる","差がちょうど 0.5 の時に問題になることを確かめる","int の値を float の枠として受け入れることを確かめる","必須キー（train_loss・val_loss）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","損失が NaN や無限大の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_overfit_gap_check as wire


class TestWireOverfitGapCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 学習損失と検証損失の差が小さければ ok が True で problems は空になる
    def test_run_ok_when_gap_is_small(self):
        result = wire.run({"train_loss": 0.4, "val_loss": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 差が 0.5 以上なら「過学習の疑い」が problems に入る
    def test_run_flags_overfit_when_gap_is_large(self):
        result = wire.run({"train_loss": 0.1, "val_loss": 0.7})
        self.assertEqual(result, {"ok": False, "problems": ["過学習の疑い"]})

    # 境界: 差がちょうど 0.5 の時は問題になる（以上の判定）
    def test_run_flags_overfit_at_exact_boundary(self):
        result = wire.run({"train_loss": 0.2, "val_loss": 0.7})
        self.assertEqual(result, {"ok": False, "problems": ["過学習の疑い"]})

    # 境界: 差が 0.5 のすぐ下（0.4999）なら問題にならない
    def test_run_no_flag_just_below_boundary(self):
        result = wire.run({"train_loss": 0.2, "val_loss": 0.6999})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 受け入れ: int の値は float の枠として受け入れ、差を判定する
    def test_run_accepts_int_values(self):
        result = wire.run({"train_loss": 1, "val_loss": 2})
        self.assertEqual(result, {"ok": False, "problems": ["過学習の疑い"]})

    # 正常系: 学習損失と検証損失が同じなら差は 0 で ok が True になる
    def test_run_ok_when_losses_equal(self):
        result = wire.run({"train_loss": 1.5, "val_loss": 1.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（train_loss）が無い時は ValueError にする
    def test_run_missing_train_loss_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"val_loss": 0.5})

    # 必須キー（val_loss）が無い時は ValueError にする
    def test_run_missing_val_loss_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"train_loss": 0.5})

    # 型が違う時（bool・文字列・None）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        bad_values = (True, False, "0.5", None)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"train_loss": bad, "val_loss": 0.5})
                with self.assertRaises(ValueError):
                    wire.run({"train_loss": 0.5, "val_loss": bad})

    # 有限でない値（NaN・無限大）は neo 側の ValueError がそのまま出る
    def test_run_non_finite_raises_value_error(self):
        for bad in (math.nan, math.inf, -math.inf):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"train_loss": bad, "val_loss": 0.5})
                with self.assertRaises(ValueError):
                    wire.run({"train_loss": 0.5, "val_loss": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.1, 0.7])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        def fake_target(train_loss: float, val_loss: float):
            return True

        with mock.patch.object(wire, "_TARGET", fake_target):
            out = wire.run({"train_loss": 0.1, "val_loss": 0.2})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"train_loss": 0.1, "val_loss": 0.7}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_overfit_gap_check_op")


if __name__ == "__main__":
    unittest.main()
