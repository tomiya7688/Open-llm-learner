# wire_list_count_check の試験（unittest）。正常系（1件・100件）、範囲外（0件・101件）、件数の表示文字列、型違い（tuple・None・str）、必須キー欠落、params の型違い（list・None）、省略時の挙動、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_list_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["1件と100件（両端）が ok になることを確かめる","0件と101件が範囲外として ok が False になり、件数の文字列が実際の件数を示すことを確かめる","tuple・None・str が list でないため ValueError になることを確かめる","items が無い時（省略を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_list_count_check as wire


class TestWireListCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 1件（下限）は ok が True で、問題は空になる
    def test_run_accepts_lower_bound_one_item(self):
        result = wire.run({"items": ["a"]})
        self.assertEqual(result, {"ok": True, "problems": [], "count_text": "1 件"})

    # 境界: 100件（上限）は ok が True になる
    def test_run_accepts_upper_bound_hundred_items(self):
        result = wire.run({"items": list(range(100))})
        self.assertTrue(result["ok"])
        self.assertEqual(result["count_text"], "100 件")

    # 範囲外: 0件は ok が False になり、問題が一件入る
    def test_run_zero_items_is_not_ok(self):
        result = wire.run({"items": []})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["count_text"], "0 件")

    # 範囲外: 101件は ok が False になり、実際の件数を示す文字列になる
    def test_run_over_upper_bound_is_not_ok(self):
        result = wire.run({"items": list(range(101))})
        self.assertFalse(result["ok"])
        self.assertEqual(result["count_text"], "101 件")
        self.assertIn("実際は 101 件", result["problems"][0])

    # 範囲外: 件数が大きすぎても count_text は実際の件数を示す（問題の数は一件）
    def test_run_large_count_reports_actual_count(self):
        result = wire.run({"items": [None] * 250})
        self.assertFalse(result["ok"])
        self.assertEqual(result["count_text"], "250 件")
        self.assertEqual(len(result["problems"]), 1)

    # 型違い: tuple は list ではないため ValueError にする
    def test_run_tuple_items_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"items": (1, 2)})

    # 型違い: None・str・int は list ではないため ValueError にする
    def test_run_non_list_items_raises_value_error(self):
        for bad in (None, "abc", 3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"items": bad})

    # 型違い: bool は整数ではないが list でもないため、items が bool の時も ValueError にする
    def test_run_bool_items_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"items": True})

    # 必須キー（items）が無い時は ValueError にする
    def test_run_missing_items_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["a"]})

    # 省略: params を省略すると空の dict とみなされ、items が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([["a"]])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の関数を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda items: True):
            out = wire.run({"items": ["a"]})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"items": ["a", "b"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_list_count_check_op")


if __name__ == "__main__":
    unittest.main()
