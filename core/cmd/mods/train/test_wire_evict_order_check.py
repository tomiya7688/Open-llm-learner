# wire_evict_order_check の試験（unittest）。正常系（順番が正しい）、範囲外（空の順番・重複）、境界（重複が複数・同じ名前が三回）、必須キー欠落、型違い（order が list でない・要素が str でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_evict_order_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["順番が正しい時に ok が True で problems が空になることを確かめる","順番が空の時に ok が False になることを確かめる","同じ名前が重なる時に重複の名前が problems に入ることを確かめる","同じ名前が三回以上出ても一回だけ記録されることを確かめる","必須キー（order）が無い時に ValueError になることを確かめる","order が list でない時に ValueError になることを確かめる","要素が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_evict_order_check as wire


class TestWireEvictOrderCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 順番が空でなく重複も無ければ ok が True で problems は空
    def test_run_ok_for_distinct_names(self):
        result = wire.run({"order": ["a", "b", "c"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 順番が空なら ok が False で「空」の問題が入る
    def test_run_empty_order_is_not_ok(self):
        result = wire.run({"order": []})
        self.assertEqual(result, {"ok": False, "problems": ["退避の順番が空"]})

    # 範囲外: 同じ名前が重なると ok が False で、重複の名前が problems に入る
    def test_run_duplicate_name_is_reported(self):
        result = wire.run({"order": ["a", "b", "a"]})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["退避の順番に重複がある: a"])

    # 境界: 同じ名前が三回出ても、重複の記録は一回だけ
    def test_run_triple_name_recorded_once(self):
        result = wire.run({"order": ["x", "x", "x"]})
        self.assertEqual(result["problems"], ["退避の順番に重複がある: x"])

    # 境界: 複数の重複は「二回目に出た順」で「、」で繋いで一件の問題にまとめる（b が先に二回目になる）
    def test_run_multiple_duplicates_in_one_problem(self):
        result = wire.run({"order": ["a", "b", "b", "a"]})
        self.assertEqual(result["problems"], ["退避の順番に重複がある: b、a"])

    # 境界: 一要素だけの順番は問題なし
    def test_run_single_item_is_ok(self):
        result = wire.run({"order": ["only"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空の文字列の名前は str として受け入れ、問題にはしない
    def test_run_empty_string_name_is_accepted(self):
        result = wire.run({"order": [""]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、order が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（order）が無い時は ValueError にする
    def test_run_missing_order_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["a"]})

    # 型が違う時（order が list でない）は ValueError にする
    def test_run_non_list_order_raises_value_error(self):
        for bad in ("a", 1, None, ("a",), {"a": 1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"order": bad})

    # 型が違う時（要素が str でない）は ValueError にする
    def test_run_non_str_item_raises_value_error(self):
        for bad in ([1], ["a", None], [["a"]], ["a", 2.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"order": bad})

    # 型が違う時（bool は要素として str でないので）は ValueError にする
    def test_run_bool_item_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"order": [True]})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"order": ["a"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda order: ["ok"]):
            out = wire.run({"order": ["a"]})
        self.assertEqual(out, {"result": ["ok"]})

    # run は params を変更しない（重複のある入力で確かめる）
    def test_run_does_not_modify_params(self):
        params = {"order": ["a", "a", "b"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_evict_order_check_op")


if __name__ == "__main__":
    unittest.main()
