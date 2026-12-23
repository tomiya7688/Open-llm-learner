# wire_train_batch_size_check の試験（unittest）。正常系（範囲内の境界値）、範囲外（0・負数・4097）、必須キー欠落、省略時、型違い（bool・float・str）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_batch_size_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の下限 1 と上限 4096 で ok が True になることを確かめる","範囲外の 0・負数・4097 で ok が False になり問題が一件あることを確かめる","batch_size の欠落と省略時に ValueError になることを確かめる","bool・float・str の型違いで ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_train_batch_size_check as wire


class TestWireTrainBatchSizeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 下限の 1 は範囲内なので ok が True で problems は空
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"batch_size": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 上限の 4096 は範囲内なので ok が True
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"batch_size": 4096})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 は下限より小さいので ok が False で問題が一件ある
    def test_run_zero_is_problem(self):
        result = wire.run({"batch_size": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負の数は問題になる
    def test_run_negative_is_problem(self):
        result = wire.run({"batch_size": -3})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 4097 は上限より大きいので問題になる
    def test_run_above_upper_bound_is_problem(self):
        result = wire.run({"batch_size": 4097})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（batch_size）が無い時は ValueError にする
    def test_run_missing_batch_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 省略: params を省略すると空の dict とみなされ、batch_size が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: bool は int として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"batch_size": bad})

    # 型違い: float や str は ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in (8.0, "8", None, [8]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"batch_size": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"batch_size": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda batch_size: True):
            out = wire.run({"batch_size": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"batch_size": 0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーがあっても batch_size を読んで検査する
    def test_run_ignores_extra_keys(self):
        result = wire.run({"batch_size": 32, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_batch_size_check_op")


if __name__ == "__main__":
    unittest.main()
