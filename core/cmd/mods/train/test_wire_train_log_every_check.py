# wire_train_log_every_check の試験（unittest）。正常系（範囲内・境界値）、範囲外（0・100001）、必須キー欠落、型違い（bool・float・str）、params の型違い（list・None）、省略時、非 dict の結果の包み、dict の結果の素通し、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_log_every_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（1 と 100000）の時に ok が True になることを確かめる","範囲外（0 と 100001）の時に ok が False で問題が一件になることを確かめる","every が無い時に ValueError になることを確かめる","every が bool・float・str の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると every が無いので ValueError になることを確かめる","neo の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","neo の戻り値が dict の時はそのまま返ることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_train_log_every_check as wire


class TestWireTrainLogEveryCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の下限 1 は問題が無く ok が True になる
    def test_run_accepts_lower_bound(self):
        result = wire.run({"every": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲内の上限 100000 は問題が無く ok が True になる
    def test_run_accepts_upper_bound(self):
        result = wire.run({"every": 100000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 は下限より小さいので ok が False で問題が一件になる
    def test_run_rejects_zero_with_one_problem(self):
        result = wire.run({"every": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 100001 は上限より大きいので ok が False になる
    def test_run_rejects_above_upper_bound(self):
        result = wire.run({"every": 100001})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（every）が無い時は ValueError にする
    def test_run_missing_every_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 10})

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_run_bool_every_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"every": bad})

    # 型が違う時（float）は ValueError にする（1.0 も整数ではないとして拒否する）
    def test_run_float_every_raises_value_error(self):
        for bad in (1.0, 10.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"every": bad})

    # 型が違う時（str や None）は ValueError にする
    def test_run_non_int_every_raises_value_error(self):
        for bad in ("10", None, [10]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"every": bad})

    # params が list の時は dict ではないので TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"every": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、every が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda every: 5):
            out = wire.run({"every": 10})
        self.assertEqual(out, {"result": 5})

    # 戻り値が dict の時は包まずに、そのまま返す
    def test_run_passes_dict_result_through(self):
        fake = {"ok": True, "problems": [], "extra": 1}
        with mock.patch.object(wire, "_TARGET", lambda every: fake):
            out = wire.run({"every": 10})
        self.assertIs(out, fake)

    # 余分なキーは無視され、every だけが neo に渡される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"every": 50, "unused": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"every": 0, "extra": "y"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_log_every_check_op")


if __name__ == "__main__":
    unittest.main()
