# wire_profile_limit_check の試験（unittest）。正常系（上限未満・上限到達）、境界（件数と上限が等しい時・1 小さい時）、範囲外（件数が負・上限が 0）、必須キー欠落、型違い（bool・float・str）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_profile_limit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["件数が上限より小さい時に ok が True で問題が空になることを確かめる","件数が上限に達した時に ok が False で「上限に達した」が入ることを確かめる","件数が上限と等しい時と 1 小さい時の境界を確かめる","件数が負・上限が 0 の時に neo 側の ValueError になることを確かめる","必須キー（count・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_profile_limit_check as wire


class TestWireProfileLimitCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が上限より小さければ ok が True で問題は空になる
    def test_run_ok_when_under_limit(self):
        result = wire.run({"count": 3, "limit": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 件数が上限以上なら ok が False で「上限に達した」が問題に入る
    def test_run_problem_when_at_or_over_limit(self):
        result = wire.run({"count": 12, "limit": 10})
        self.assertEqual(result, {"ok": False, "problems": ["上限に達した"]})

    # 境界: 件数が上限と等しい時は上限に達したとみなす
    def test_run_boundary_count_equal_limit(self):
        result = wire.run({"count": 5, "limit": 5})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["上限に達した"])

    # 境界: 件数が上限より 1 小さい時はまだ ok が True
    def test_run_boundary_count_one_below_limit(self):
        result = wire.run({"count": 4, "limit": 5})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界: 件数 0 で上限 1 の時は ok が True
    def test_run_boundary_zero_count_minimum_limit(self):
        result = wire.run({"count": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が負なら neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": -1, "limit": 5})

    # 範囲外: 上限が 0 なら neo 側の ValueError がそのまま出る
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 0, "limit": 0})

    # 省略: params を省略すると空の dict とみなされ、count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 5})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 1})

    # 型が違う時（bool）は ValueError にする（bool は整数として扱わない）
    def test_run_bool_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": True, "limit": 5})
        with self.assertRaises(ValueError):
            wire.run({"count": 1, "limit": False})

    # 型が違う時（float・str）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in (1.0, "3", None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad, "limit": 5})
                with self.assertRaises(ValueError):
                    wire.run({"count": 1, "limit": bad})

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
        with mock.patch.object(wire, "_TARGET", lambda count, limit: True):
            out = wire.run({"count": 1, "limit": 2})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 12, "limit": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_profile_limit_check_op")


if __name__ == "__main__":
    unittest.main()
