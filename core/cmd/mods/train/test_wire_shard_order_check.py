# wire_shard_order_check の試験（unittest）。正常系（連番・単一要素）、順序違い・重複・欠番の検出、空の列、必須キー欠落、型違い（list でない・要素が int でない・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_shard_order_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["0 から順の列で ok が True になることを確かめる","順序違い・重複・欠番で ok が False と問題の一覧になることを確かめる","空の列で neo 側の ValueError になることを確かめる","必須キー（indices）が無い時に ValueError になることを確かめる","型が違う時（list でない、要素が int でない、bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_shard_order_check as wire


class TestWireShardOrderCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 0, 1, 2 の順なら ok が True で問題の一覧が空になる
    def test_run_returns_ok_for_sequential_indices(self):
        result = wire.run({"indices": [0, 1, 2]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 要素が一つで 0 の時も連番として ok が True になる
    def test_run_single_zero_is_ok(self):
        result = wire.run({"indices": [0]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 並べ替えると集合は合うが、先頭からの順が違えば ok が False になる
    def test_run_out_of_order_is_not_ok(self):
        result = wire.run({"indices": [1, 0]})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["分割番号が連番でない"])

    # 範囲外: 重複がある時は ok が False になる
    def test_run_duplicate_is_not_ok(self):
        result = wire.run({"indices": [0, 0, 1]})
        self.assertFalse(result["ok"])

    # 範囲外: 欠番がある時は ok が False になる（0 から始まっても連番にならない）
    def test_run_gap_is_not_ok(self):
        result = wire.run({"indices": [0, 2]})
        self.assertFalse(result["ok"])

    # 範囲外: 0 から始まらない列は ok が False になる
    def test_run_not_starting_at_zero_is_not_ok(self):
        result = wire.run({"indices": [1, 2, 3]})
        self.assertFalse(result["ok"])

    # 境界: 空の列は neo 側の ValueError がそのまま出る
    def test_run_empty_indices_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"indices": []})

    # 省略: params を省略すると空の dict とみなされ、indices が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（indices）が無い時は ValueError にする
    def test_run_missing_indices_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": [0, 1]})

    # 型が違う時（indices が list でない）は ValueError にする
    def test_run_non_list_indices_raises_value_error(self):
        for bad in ("012", (0, 1), 1, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"indices": bad})

    # 型が違う時（要素が int でない）は ValueError にする
    def test_run_non_int_element_raises_value_error(self):
        for bad in ([0, "1"], [0, 1.0], [0, None]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"indices": bad})

    # 型が違う時（要素が bool）は int の型違いとして ValueError にする
    def test_run_bool_element_raises_value_error(self):
        for bad in ([True], [0, False]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"indices": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"indices": [0]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda indices: True):
            out = wire.run({"indices": [0]})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"indices": [1, 0]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_shard_order_check_op")


if __name__ == "__main__":
    unittest.main()
