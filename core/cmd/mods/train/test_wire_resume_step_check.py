# wire_resume_step_check の試験（unittest）。範囲内・境界・範囲外の結果、必須キー欠落、bool や文字列などの型違い、total_steps が 1 未満の時の neo 側の ValueError、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_resume_step_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内で ok が True と problems の空の一覧になることを確かめる","0 と total_steps ちょうどの境界が範囲内になることを確かめる","範囲外（負の値・総数超過）で ok が False と問題の一覧になることを確かめる","必須キー（resume_step・total_steps）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str・None）に ValueError になることを確かめる","total_steps が 1 未満の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_resume_step_check as wire


class TestWireResumeStepCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内なら ok が True と空の problems を返す
    def test_run_in_range_returns_ok(self):
        result = wire.run({"resume_step": 5, "total_steps": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 再開位置が 0 の時は範囲内とする
    def test_run_zero_resume_step_is_in_range(self):
        result = wire.run({"resume_step": 0, "total_steps": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 再開位置が総ステップ数ちょうどの時は範囲内とする
    def test_run_resume_step_equal_total_is_in_range(self):
        result = wire.run({"resume_step": 10, "total_steps": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 再開位置が負の時は ok が False と問題の一覧を返す
    def test_run_negative_resume_step_is_out_of_range(self):
        result = wire.run({"resume_step": -1, "total_steps": 10})
        self.assertEqual(result, {"ok": False, "problems": ["再開位置が範囲外"]})

    # 範囲外: 再開位置が総ステップ数を超える時は ok が False と問題の一覧を返す
    def test_run_resume_step_over_total_is_out_of_range(self):
        result = wire.run({"resume_step": 11, "total_steps": 10})
        self.assertEqual(result, {"ok": False, "problems": ["再開位置が範囲外"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（resume_step）が無い時は ValueError にする
    def test_run_missing_resume_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total_steps": 10})

    # 必須キー（total_steps）が無い時は ValueError にする
    def test_run_missing_total_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"resume_step": 3})

    # 型が違う時（bool）は、整数の引数としては ValueError にする
    def test_run_bool_values_raise_value_error(self):
        cases = [
            {"resume_step": True, "total_steps": 10},
            {"resume_step": 1, "total_steps": False},
        ]
        for params in cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（float・str・None）は ValueError にする
    def test_run_wrong_type_values_raise_value_error(self):
        cases = [
            {"resume_step": 1.5, "total_steps": 10},
            {"resume_step": "3", "total_steps": 10},
            {"resume_step": 1, "total_steps": "10"},
            {"resume_step": None, "total_steps": 10},
        ]
        for params in cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 範囲の違い: total_steps が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_total_steps_below_one_raises_value_error(self):
        for bad in (0, -3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"resume_step": 0, "total_steps": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"resume_step": 1, "total_steps": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda resume_step, total_steps: True):
            out = wire.run({"resume_step": 1, "total_steps": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"resume_step": 12, "total_steps": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、必要な引数だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"resume_step": 2, "total_steps": 10, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_resume_step_check_op")


if __name__ == "__main__":
    unittest.main()
