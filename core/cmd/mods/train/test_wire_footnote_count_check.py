# wire_footnote_count_check の試験（unittest）。正常系（上限以下・上限と同数・超過）、境界（0 と 1）、必須キー欠落、型違い（文字列・float・bool）、範囲外（負の件数・上限 0）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_footnote_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["件数が上限以下の時に ok が True になることを確かめる","件数が上限と同じ時も ok が True になることを確かめる","件数が上限を超えた時に ok が False と問題の一覧になることを確かめる","件数 0 と上限 1 の境界を確かめる","必須キー（count・limit）が無い時に ValueError になることを確かめる","型が違う時（文字列・float・bool）に ValueError になることを確かめる","範囲外（件数が負・上限が 0）の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_footnote_count_check as wire


class TestWireFootnoteCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が上限より少ない時は ok が True で problems が空になる
    def test_run_ok_when_under_limit(self):
        result = wire.run({"count": 2, "limit": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数と上限が同じ時は許すので ok が True になる
    def test_run_ok_when_equal_to_limit(self):
        result = wire.run({"count": 3, "limit": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が上限を超えると ok が False になり、問題が一つ付く
    def test_run_reports_problem_when_over_limit(self):
        result = wire.run({"count": 4, "limit": 3})
        self.assertEqual(result, {"ok": False, "problems": ["補足が多すぎる"]})

    # 境界: 件数 0 と上限 1 の最小値の組でも ok が True になる
    def test_run_minimum_boundary_values(self):
        result = wire.run({"count": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数 2 と上限 1 は超過として ok が False になる
    def test_run_two_over_one_is_problem(self):
        result = wire.run({"count": 2, "limit": 1})
        self.assertEqual(result["ok"], False)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 3})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 3})

    # 型が違う時（文字列・float・None）は ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in ("3", 1.5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad, "limit": 3})
                with self.subTest(slot="limit", bad=bad):
                    with self.assertRaises(ValueError):
                        wire.run({"count": 1, "limit": bad})

    # 型が違う時（bool）は int の仲間でも ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": True, "limit": 3})
        with self.assertRaises(ValueError):
            wire.run({"count": 1, "limit": False})

    # 範囲外: 件数が負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": -1, "limit": 3})

    # 範囲外: 上限が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 0, "limit": 0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([3, 3])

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
        params = {"count": 4, "limit": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_footnote_count_check_op")


if __name__ == "__main__":
    unittest.main()
