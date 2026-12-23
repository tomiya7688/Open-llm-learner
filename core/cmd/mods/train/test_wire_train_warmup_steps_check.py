# wire_train_warmup_steps_check の試験（unittest）。正常系（手数が足りる・足りない）、境界（warmup と total が等しい、0 手、total 1）、範囲外（負の warmup、total が 0 以下）、必須キー欠落、型違い（bool・文字列・小数）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_warmup_steps_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["ウォームアップが総手数より少ない時に ok が True で problems が空になることを確かめる","ウォームアップが総手数以上の時に ok が False で問題が一件になることを確かめる","境界（一つ少ない時、等しい時、ウォームアップ 0・総手数 1）を確かめる","範囲外（負のウォームアップ、総手数 0 以下）が ValueError になることを確かめる","必須キー（warmup_steps・total_steps）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると必須キー欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_train_warmup_steps_check as wire


class TestWireTrainWarmupStepsCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: ウォームアップが総手数より少ないと ok が True で問題が空になる
    def test_run_ok_when_warmup_less_than_total(self):
        result = wire.run({"warmup_steps": 10, "total_steps": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: ウォームアップが総手数以上なら ok が False で問題が一件になる
    def test_run_problem_when_warmup_not_less_than_total(self):
        result = wire.run({"warmup_steps": 100, "total_steps": 100})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("100", result["problems"][0])

    # 境界: ウォームアップが総手数より一つ少ない時は ok が True になる
    def test_run_boundary_one_less_than_total_is_ok(self):
        result = wire.run({"warmup_steps": 99, "total_steps": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: ウォームアップが 0 手で総手数が 1 の時は ok が True になる
    def test_run_boundary_zero_warmup_and_one_total_is_ok(self):
        result = wire.run({"warmup_steps": 0, "total_steps": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: ウォームアップと総手数が等しい時は ok が False になる
    def test_run_boundary_equal_is_problem(self):
        result = wire.run({"warmup_steps": 5, "total_steps": 5})
        self.assertFalse(result["ok"])

    # 範囲外: ウォームアップが負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_warmup_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"warmup_steps": -1, "total_steps": 10})

    # 範囲外: 総手数が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"warmup_steps": 0, "total_steps": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（warmup_steps）が無い時は ValueError にする
    def test_run_missing_warmup_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total_steps": 10})

    # 必須キー（total_steps）が無い時は ValueError にする
    def test_run_missing_total_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"warmup_steps": 1})

    # 型が違う時（bool）は ValueError にする（bool は int として扱わない）
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"warmup_steps": True, "total_steps": 10})
        with self.assertRaises(ValueError):
            wire.run({"warmup_steps": 1, "total_steps": False})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", 1.5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"warmup_steps": bad, "total_steps": 10})
                with self.assertRaises(ValueError):
                    wire.run({"warmup_steps": 1, "total_steps": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"warmup_steps": 1, "total_steps": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda warmup_steps, total_steps: True):
            out = wire.run({"warmup_steps": 1, "total_steps": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"warmup_steps": 100, "total_steps": 100}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_warmup_steps_check_op")


if __name__ == "__main__":
    unittest.main()
