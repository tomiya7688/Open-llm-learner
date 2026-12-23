# wire_idle_yield_check の試験（unittest）。正常系（譲る・要求が無い）、譲らない時の問題、要求が無い時の譲り、必須キー欠落、型違い（bool でない・int を bool 欄へ）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_idle_yield_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["要求中で譲る時に ok が True で problems が空になることを確かめる","要求中で譲らない時に ok が False で問題が一件になることを確かめる","要求が無い時は譲りの有無によらず ok が True になることを確かめる","必須キー（other_requested・yields）が無い時に ValueError になることを確かめる","型が違う時（int や文字列）に ValueError になることを確かめる","bool 以外を bool の欄に入れた時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略された時は空の dict とみなされ、必須キーが無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_idle_yield_check as wire


class TestWireIdleYieldCheck(unittest.TestCase):
    # {"責務":"run の正常系・譲らない時・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 要求中で譲る時は問題が無く ok が True になる
    def test_run_yields_when_requested_is_ok(self):
        result = wire.run({"other_requested": True, "yields": True})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 要求中に譲らない時は ok が False になり、問題が一件入る
    def test_run_requested_without_yield_reports_problem(self):
        result = wire.run({"other_requested": True, "yields": False})
        self.assertEqual(result, {"ok": False, "problems": ["他の作業と資源を争う"]})

    # 正常系: 要求が無い時は譲らなくても ok が True になる
    def test_run_not_requested_is_ok_without_yield(self):
        result = wire.run({"other_requested": False, "yields": False})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 要求が無く譲る時も ok が True になる
    def test_run_not_requested_is_ok_with_yield(self):
        result = wire.run({"other_requested": False, "yields": True})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（other_requested）が無い時は ValueError にする
    def test_run_missing_other_requested_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"yields": True})

    # 必須キー（yields）が無い時は ValueError にする
    def test_run_missing_yields_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other_requested": True})

    # 型が違う時（bool の欄に int を入れる）は bool を期待するので ValueError にする
    def test_run_int_in_bool_slot_raises_value_error(self):
        for bad in (0, 1, 2):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"other_requested": bad, "yields": True})
                with self.assertRaises(ValueError):
                    wire.run({"other_requested": True, "yields": bad})

    # 型が違う時（文字列や None）は ValueError にする
    def test_run_non_bool_values_raise_value_error(self):
        for bad in ("true", None, 1.0, ["x"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"other_requested": bad, "yields": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([True, True])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda other_requested, yields: True):
            out = wire.run({"other_requested": True, "yields": True})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"other_requested": True, "yields": False}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_idle_yield_check_op")


if __name__ == "__main__":
    unittest.main()
