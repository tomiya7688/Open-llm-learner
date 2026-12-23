# wire_shard_count_check の試験（unittest）。正常系（範囲内・下限・上限）、範囲外（0・10001 など、neo 側の problems として返る）、必須キー欠落、型違い（bool・float・str・None）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_shard_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True と problems の空の一覧が返ることを確かめる","下限と上限の値が範囲内として通ることを確かめる","範囲外の値で ok が False と問題の一覧が返ることを確かめる","shard_count が無い時に ValueError になることを確かめる","型が違う時（bool・float・str・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると shard_count が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_shard_count_check as wire


class TestWireShardCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems が空の一覧になる
    def test_run_returns_ok_for_valid_count(self):
        result = wire.run({"shard_count": 8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 1 は範囲内として ok が True になる
    def test_run_accepts_minimum_count(self):
        result = wire.run({"shard_count": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 10000 は範囲内として ok が True になる
    def test_run_accepts_maximum_count(self):
        result = wire.run({"shard_count": 10000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 は下限未満なので ok が False と問題の一件になる（例外にしない）
    def test_run_zero_reports_problem(self):
        result = wire.run({"shard_count": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負の値は下限未満なので ok が False になる
    def test_run_negative_reports_problem(self):
        result = wire.run({"shard_count": -3})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 10001 は上限超えなので ok が False と問題の一件になる
    def test_run_above_maximum_reports_problem(self):
        result = wire.run({"shard_count": 10001})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 問題がある時は ok が False で、problems は neo 側の文言をそのまま保つ
    def test_run_keeps_neo_problem_text(self):
        result = wire.run({"shard_count": 0})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["シャード数は 1 以上である必要があります"]},
        )

    # 必須キー（shard_count）が無い時は ValueError にする
    def test_run_missing_shard_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 8})

    # 省略: params を省略すると空の dict とみなされ、shard_count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: bool は int として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"shard_count": bad})

    # 型違い: float・str・None は int ではないので ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in (2.0, "8", None, [8]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"shard_count": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"shard_count": 8}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda shard_count: True):
            out = wire.run({"shard_count": 8})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"shard_count": 0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_shard_count_check_op")


if __name__ == "__main__":
    unittest.main()
