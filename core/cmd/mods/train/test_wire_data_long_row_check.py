# wire_data_long_row_check の試験（unittest）。正常系（上限以内・上限超過）、境界（上限と同数）、省略（params なし）、必須キー欠落、型違い（bool・文字列・小数）、負の値、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_long_row_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以内の時に ok が True になることを確かめる","上限を超えた時に ok が False と問題の一覧になることを確かめる","long_count と limit が同じ時は上限以内として扱うことを確かめる","params を省略すると空の dict とみなされ ValueError になることを確かめる","必須キー（long_count・limit）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数）に ValueError になることを確かめる","値が 0 未満の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_long_row_check as wire


class TestWireDataLongRowCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 長すぎる行が上限以内なら ok が True で問題の一覧は空になる
    def test_run_ok_when_under_limit(self):
        result = wire.run({"long_count": 0, "limit": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 長すぎる行が上限を超えたら ok が False で問題を一件含む
    def test_run_problem_when_over_limit(self):
        result = wire.run({"long_count": 5, "limit": 3})
        self.assertEqual(result, {"ok": False, "problems": ["長すぎる行が多い"]})

    # 境界: 長すぎる行の数が上限と同じなら上限以内として ok が True になる
    def test_run_boundary_equal_is_ok(self):
        result = wire.run({"long_count": 3, "limit": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限が 0 で行の数が 1 なら超過として扱う
    def test_run_zero_limit_with_one_long_row_is_problem(self):
        result = wire.run({"long_count": 1, "limit": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["長すぎる行が多い"])

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（long_count）が無い時は ValueError にする
    def test_run_missing_long_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 3})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"long_count": 1})

    # 型が違う時（bool）は整数の引数として ValueError にする
    def test_run_bool_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"long_count": True, "limit": 3})
        with self.assertRaises(ValueError):
            wire.run({"long_count": 1, "limit": False})

    # 型が違う時（文字列・小数）は ValueError にする
    def test_run_non_int_values_raise_value_error(self):
        for bad in ("3", 1.5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"long_count": bad, "limit": 3})
                with self.assertRaises(ValueError):
                    wire.run({"long_count": 1, "limit": bad})

    # 範囲外: 値が 0 未満の時は neo 側の ValueError がそのまま出る
    def test_run_negative_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"long_count": -1, "limit": 3})
        with self.assertRaises(ValueError):
            wire.run({"long_count": 1, "limit": -1})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"long_count": 1, "limit": 3}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda long_count, limit: True):
            out = wire.run({"long_count": 1, "limit": 3})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"long_count": 5, "limit": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_long_row_check_op")


if __name__ == "__main__":
    unittest.main()
