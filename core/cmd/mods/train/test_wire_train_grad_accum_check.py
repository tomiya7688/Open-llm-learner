# wire_train_grad_accum_check の試験（unittest）。正常系（範囲内・範囲の境界）、範囲外（0・1025）、省略と必須キー欠落、型違い（bool・float・str・None）、params の型違い、非 dict の結果の包み、dict の結果の素通し、呼び出しの引数、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_grad_accum_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（1 と 1024）で ok が True になることを確かめる","範囲外（0 と 1025）で ok が False と問題の一覧になることを確かめる","params の省略と必須キー欠落で ValueError になることを確かめる","型が違う時（bool・float・str・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","neo の戻り値が dict の時にそのまま返ることを確かめる","余分なキーは無視され、neo には accum_steps だけが渡ることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_train_grad_accum_check as wire


class TestWireTrainGradAccumCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 境界: 下限の 1 は範囲内で ok が True、問題の一覧は空になる
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"accum_steps": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限の 1024 は範囲内で ok が True になる
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"accum_steps": 1024})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 は下限未満なので ok が False で、問題が一件入る
    def test_run_zero_is_out_of_range(self):
        result = wire.run({"accum_steps": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 1025 は上限超えなので ok が False で、問題が一件入る
    def test_run_above_upper_bound_is_out_of_range(self):
        result = wire.run({"accum_steps": 1025})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、必須キー accum_steps が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（accum_steps）が無い時は ValueError にする
    def test_run_missing_accum_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 4})

    # 型が違う時（bool）は整数として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"accum_steps": bad})

    # 型が違う時（float・str・None）は ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in (2.0, "4", None, [4]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"accum_steps": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"accum_steps": 4}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda accum_steps: 5):
            out = wire.run({"accum_steps": 4})
        self.assertEqual(out, {"result": 5})

    # 戻り値が dict の時は包まず、そのまま返す
    def test_run_returns_dict_result_as_is(self):
        expected = {"ok": True, "problems": [], "extra": "x"}
        with mock.patch.object(wire, "_TARGET", lambda accum_steps: expected):
            out = wire.run({"accum_steps": 4})
        self.assertIs(out, expected)

    # 余分なキーは無視され、neo の関数には accum_steps だけが渡る
    def test_run_passes_only_declared_arguments(self):
        calls = []

        # 型ヒントを読めるように通常の関数で差し替え、渡された引数を記録する
        def spy(accum_steps: int) -> dict:
            calls.append({"accum_steps": accum_steps})
            return {"ok": True, "problems": []}

        with mock.patch.object(wire, "_TARGET", spy):
            wire.run({"accum_steps": 8, "unused": "x"})
        self.assertEqual(calls, [{"accum_steps": 8}])

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"accum_steps": 0, "unused": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_grad_accum_check_op")


if __name__ == "__main__":
    unittest.main()
