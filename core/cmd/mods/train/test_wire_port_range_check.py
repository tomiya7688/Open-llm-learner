# wire_port_range_check の試験（unittest）。正常系（範囲内・範囲外）、境界（1024・65535 と その外側）、型違い（bool・float・str）、必須キー欠落、params の型違いと省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_port_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内のポートで ok が True と空の problems になることを確かめる","範囲外のポートで ok が False と既定の問題文になることを確かめる","1024 と 65535 は範囲内、1023 と 65536 は範囲外になることを確かめる","bool・float・str の port は ValueError になることを確かめる","port が無い時は ValueError になることを確かめる","params が list や None の時は TypeError になることを確かめる","params を省略すると port の欠落として ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_port_range_check as wire


class TestWirePortRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内のポートは ok が True で problems が空になる
    def test_run_in_range_returns_ok(self):
        result = wire.run({"port": 8080})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 範囲より小さいポートは ok が False で問題の文が入る
    def test_run_below_range_returns_problem(self):
        result = wire.run({"port": 80})
        self.assertEqual(result, {"ok": False, "problems": ["ポートが範囲外"]})

    # 範囲外: 範囲より大きいポートは ok が False で問題の文が入る
    def test_run_above_range_returns_problem(self):
        result = wire.run({"port": 70000})
        self.assertEqual(result, {"ok": False, "problems": ["ポートが範囲外"]})

    # 境界: 下限 1024 と上限 65535 はどちらも範囲内
    def test_run_inclusive_bounds_are_in_range(self):
        for port in (1024, 65535):
            with self.subTest(port=port):
                self.assertTrue(wire.run({"port": port})["ok"])

    # 境界: 下限の一つ下 1023 と上限の一つ上 65536 は範囲外
    def test_run_just_outside_bounds_is_out_of_range(self):
        for port in (1023, 65536):
            with self.subTest(port=port):
                self.assertFalse(wire.run({"port": port})["ok"])

    # 型違い: bool の port は整数として扱わず ValueError にする
    def test_run_bool_port_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"port": bad})

    # 型違い: float や str の port は ValueError にする
    def test_run_non_int_port_raises_value_error(self):
        for bad in (8080.0, "8080", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"port": bad})

    # 必須キー（port）が無い時は ValueError にする
    def test_run_missing_port_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 8080})

    # 省略: params を省略すると空の dict とみなされ、port が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([8080])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（関数を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda port: 5):
            out = wire.run({"port": 8080})
        self.assertEqual(out, {"result": 5})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"port": 80}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_port_range_check_op")


if __name__ == "__main__":
    unittest.main()
