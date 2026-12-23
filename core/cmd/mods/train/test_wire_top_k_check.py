# wire_top_k_check の試験（unittest）。正常系（通常値・境界 0 と 1000）、範囲外（負の値・1001）、必須キー欠落、型違い（bool・float・str・None）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_top_k_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["通常の値で ok が True と注記を返すことを確かめる","境界の 0（無効）と 1000 が有効になることを確かめる","範囲外の値で ok が False と問題の一覧になることを確かめる","必須キー（top_k）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_top_k_check as wire


class TestWireTopKCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値は ok が True、問題は空、注記は上位 k 件の説明になる
    def test_run_valid_value_returns_ok_with_note(self):
        result = wire.run({"top_k": 10})
        self.assertEqual(result, {"ok": True, "problems": [], "note": "上位 10 件の候補に絞る"})

    # 境界: 0 は有効（無効の注記＝全候補を使う）として ok が True になる
    def test_run_zero_is_valid_and_means_disabled(self):
        result = wire.run({"top_k": 0})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["note"], "無効（全候補を使う）")

    # 境界: 上限の 1000 は有効として ok が True になる
    def test_run_upper_bound_is_valid(self):
        result = wire.run({"top_k": 1000})
        self.assertTrue(result["ok"])
        self.assertEqual(result["note"], "上位 1000 件の候補に絞る")

    # 範囲外: 負の値は ok が False になり、問題が一件入る
    def test_run_negative_value_reports_one_problem(self):
        result = wire.run({"top_k": -1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("-1", result["problems"][0])

    # 範囲外: 上限を超える 1001 は ok が False になり、注記は範囲外の説明になる
    def test_run_above_upper_bound_reports_problem_and_note(self):
        result = wire.run({"top_k": 1001})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["note"], "範囲外（0〜1000）のため使い方を決められません")

    # 必須キー（top_k）が無い時は ValueError にする
    def test_run_missing_top_k_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 5})

    # 省略: params を省略すると空の dict とみなされ、top_k が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時は ValueError にする（bool は int の型違いとして扱う）
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"top_k": bad})

    # 型が違う時（float・str・None）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1.0, "5", None, [5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"top_k": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"top_k": 5}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda top_k: 3):
            out = wire.run({"top_k": 5})
        self.assertEqual(out, {"result": 3})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"top_k": 1001}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、top_k だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"top_k": 7, "extra": "x"})
        self.assertTrue(result["ok"])
        self.assertEqual(result["note"], "上位 7 件の候補に絞る")

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_top_k_check_op")


if __name__ == "__main__":
    unittest.main()
