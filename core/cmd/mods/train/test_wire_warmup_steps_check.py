# wire_warmup_steps_check の試験（unittest）。正常系（範囲内・境界）、範囲外（ウォームアップが長すぎる）、neo 側の範囲エラー、必須キー欠落、型違い（bool・文字列・float）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_warmup_steps_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["ウォームアップが総ステップ以内の時に ok が True で problems が空になることを確かめる","ウォームアップが総ステップと等しい時は境界として ok になることを確かめる","ウォームアップが総ステップを超える時に問題が一件入ることを確かめる","neo 側の範囲外（負の値、総ステップが 0）が ValueError になることを確かめる","必須キー（warmup_steps・total_steps）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・float）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると必須キー欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_warmup_steps_check as wire


class TestWireWarmupStepsCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: ウォームアップが総ステップ以内なら ok が True で problems が空になる
    def test_run_ok_when_warmup_within_total(self):
        result = wire.run({"warmup_steps": 10, "total_steps": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: ウォームアップが総ステップと等しい時は ok になる
    def test_run_ok_at_boundary_equal(self):
        result = wire.run({"warmup_steps": 100, "total_steps": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: ウォームアップが 0 の時は ok になる
    def test_run_ok_when_warmup_zero(self):
        result = wire.run({"warmup_steps": 0, "total_steps": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: ウォームアップが総ステップを超えると問題が一件入り ok が False になる
    def test_run_problem_when_warmup_exceeds_total(self):
        result = wire.run({"warmup_steps": 101, "total_steps": 100})
        self.assertEqual(result, {"ok": False, "problems": ["ウォームアップが長すぎる"]})

    # 範囲外（neo 側）: ウォームアップが負なら neo 側の ValueError になる
    def test_run_negative_warmup_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"warmup_steps": -1, "total_steps": 10})

    # 範囲外（neo 側）: 総ステップが 0 なら neo 側の ValueError になる
    def test_run_total_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"warmup_steps": 0, "total_steps": 0})

    # 必須キー（warmup_steps）が無い時は ValueError にする
    def test_run_missing_warmup_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total_steps": 10})

    # 必須キー（total_steps）が無い時は ValueError にする
    def test_run_missing_total_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"warmup_steps": 1})

    # 型違い: bool は int の型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"warmup_steps": True, "total_steps": 10})
        with self.assertRaises(ValueError):
            wire.run({"warmup_steps": 1, "total_steps": False})

    # 型違い: 文字列や float は int の型違いとして ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", 1.5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"warmup_steps": bad, "total_steps": 10})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1, 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の代わりに差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda warmup_steps, total_steps: True):
            out = wire.run({"warmup_steps": 1, "total_steps": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"warmup_steps": 200, "total_steps": 100}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_warmup_steps_check_op")


if __name__ == "__main__":
    unittest.main()
