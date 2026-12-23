# wire_power_limit_check の試験（unittest）。正常系（範囲内）、境界（10 と 1000 を含む）、範囲外（problems に理由が入る）、必須キー欠落、型違い（float・bool・None・文字列）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_power_limit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True と problems の空を返すことを確かめる","上下限ちょうどの値が範囲内になることを確かめる","範囲外の値で ok が False と理由の一覧を返すことを確かめる","必須キー（watts）が無い時に ValueError になることを確かめる","型が違う時（float・bool・None・文字列）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_power_limit_check as wire


class TestWirePowerLimitCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems が空の dict を返す
    def test_run_returns_ok_within_range(self):
        result = wire.run({"watts": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限ちょうど（10）と上限ちょうど（1000）は範囲内として ok になる
    def test_run_accepts_min_and_max_boundaries(self):
        for watts in (wire_min(), wire_max()):
            with self.subTest(watts=watts):
                result = wire.run({"watts": watts})
                self.assertTrue(result["ok"])
                self.assertEqual(result["problems"], [])

    # 範囲外: 下限未満（9）は ok が False になり、下限の理由が一件入る
    def test_run_below_min_reports_problem(self):
        result = wire.run({"watts": 9})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("10 W 以上", result["problems"][0])

    # 範囲外: 上限超過（1001）は ok が False になり、上限の理由が一件入る
    def test_run_above_max_reports_problem(self):
        result = wire.run({"watts": 1001})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("1000 W 以下", result["problems"][0])

    # 範囲外: 負の値は下限未満として ok が False になる（例外にはならない）
    def test_run_negative_value_is_out_of_range(self):
        result = wire.run({"watts": -5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、watts が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（watts）が無い時は ValueError にする
    def test_run_missing_watts_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 100})

    # 型が違う時（float・bool・None・文字列）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (100.0, True, None, "100"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"watts": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"watts": 100}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda watts: True):
            out = wire.run({"watts": 100})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"watts": 5000}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_power_limit_check_op")


# {"責務":"境界値の下限を neo 側の定数から取り出す","処理":["MIN_WATTS の値を返す"],"引数":{},"戻り値":{"型":"int","内容":"電力上限の下限（ワット）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
def wire_min() -> int:
    import neo_power_limit_check as neo

    return neo.MIN_WATTS


# {"責務":"境界値の上限を neo 側の定数から取り出す","処理":["MAX_WATTS の値を返す"],"引数":{},"戻り値":{"型":"int","内容":"電力上限の上限（ワット）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
def wire_max() -> int:
    import neo_power_limit_check as neo

    return neo.MAX_WATTS


if __name__ == "__main__":
    unittest.main()
