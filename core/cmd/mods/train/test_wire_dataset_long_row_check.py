# wire_dataset_long_row_check の試験（unittest）。正常系（上限以下・上限超え）、境界（同じ値・上限の一つ上）、範囲外（負の longest、limit が 1 未満）、必須キー欠落、型違い（bool・文字列・float）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_dataset_long_row_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下なら ok が True で problems が空になることを確かめる","上限を超えたら ok が False で problems に一件入ることを確かめる","longest と limit が同じ値の時は上限以下として扱われることを確かめる","longest が負、または limit が 1 未満の時に neo 側の ValueError になることを確かめる","必須キー（longest・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・float）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_dataset_long_row_check as wire


class TestWireDatasetLongRowCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 最長の行が上限より短ければ ok が True で problems が空になる
    def test_run_ok_when_longest_below_limit(self):
        result = wire.run({"longest": 3, "limit": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 最長の行が上限を超えれば ok が False で問題が一件入る
    def test_run_problem_when_longest_above_limit(self):
        result = wire.run({"longest": 11, "limit": 10})
        self.assertEqual(result, {"ok": False, "problems": ["長すぎる行がある"]})

    # 境界: 最長の行と上限が同じなら上限以下として ok が True になる
    def test_run_boundary_equal_is_ok(self):
        result = wire.run({"longest": 10, "limit": 10})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 上限の一つ上は超過として問題になる
    def test_run_boundary_one_over_is_problem(self):
        result = wire.run({"longest": 6, "limit": 5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 最長が 0 で上限が 1 なら ok が True になる
    def test_run_zero_longest_is_ok(self):
        result = wire.run({"longest": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: longest が負なら neo 側の ValueError になる
    def test_run_negative_longest_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"longest": -1, "limit": 10})

    # 範囲外: limit が 1 未満なら neo 側の ValueError になる
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"longest": 3, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（longest）が無い時は ValueError にする
    def test_run_missing_longest_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 10})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"longest": 3})

    # 型が違う時（bool・文字列・float）は ValueError にする（bool は int として扱わない）
    def test_run_wrong_type_raises_value_error(self):
        bad_cases = [
            {"longest": True, "limit": 10},
            {"longest": 3, "limit": False},
            {"longest": "3", "limit": 10},
            {"longest": 3, "limit": 10.0},
            {"longest": None, "limit": 10},
        ]
        for params in bad_cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([3, 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda longest, limit: True):
            out = wire.run({"longest": 3, "limit": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"longest": 11, "limit": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_dataset_long_row_check_op")


if __name__ == "__main__":
    unittest.main()
