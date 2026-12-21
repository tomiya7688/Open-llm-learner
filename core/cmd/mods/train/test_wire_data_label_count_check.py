# wire_data_label_count_check の試験（unittest）。正常系（上限以下・上限超過）、境界（0・1000・1001）、範囲外（負の値）、必須キー欠落、型違い（bool・文字列・float・None）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_label_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下の count で ok が True と問題の空一覧になることを確かめる","上限を超える count で問題「ラベルの種類が多すぎる」が入ることを確かめる","境界値 0・1000・1001 の判定を確かめる","負の値で neo 側の ValueError になることを確かめる","必須キー（count）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・float・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_label_count_check as wire


class TestWireDataLabelCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 上限以下の count なら ok が True で問題の一覧は空になる
    def test_run_ok_when_count_within_limit(self):
        result = wire.run({"count": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 上限を超える count なら ok が False で問題が一件入る
    def test_run_problem_when_count_exceeds_limit(self):
        result = wire.run({"count": 1001})
        self.assertEqual(result, {"ok": False, "problems": ["ラベルの種類が多すぎる"]})

    # 境界: 0 は範囲内（ok が True）
    def test_run_zero_is_ok(self):
        self.assertEqual(wire.run({"count": 0}), {"ok": True, "problems": []})

    # 境界: 上限ちょうど 1000 は範囲内（ok が True）
    def test_run_limit_value_is_ok(self):
        self.assertEqual(wire.run({"count": 1000}), {"ok": True, "problems": []})

    # 境界: 上限 +1 の 1001 は問題になる
    def test_run_limit_plus_one_is_problem(self):
        self.assertFalse(wire.run({"count": 1001})["ok"])

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": -1})

    # 省略: params を省略すると空の dict とみなされ、count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_run_bool_count_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # 型が違う時（文字列・float・None）は ValueError にする
    def test_run_wrong_type_count_raises_value_error(self):
        for bad in ("10", 1.5, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"count": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: [count]):
            out = wire.run({"count": 3})
        self.assertEqual(out, {"result": [3]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 1001}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_label_count_check_op")


if __name__ == "__main__":
    unittest.main()
