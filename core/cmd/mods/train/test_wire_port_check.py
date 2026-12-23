# wire_port_check の試験（unittest）。正常系（予約ポートでない・予約ポート）、範囲の境界（1・65535・0・65536）、必須キー欠落、型違い（文字列・float・bool・None）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_port_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内で予約ポートでない時に ok が True で problems が空になることを確かめる","予約ポートの時に ok が True で警告が一件になることを確かめる","範囲の境界（1・1023・1024・65535）の結果を確かめる","範囲外（0・65536）の時に ok が False になることを確かめる","必須キー（port）が無い時に ValueError になることを確かめる","型が違う時（文字列・float・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_port_check as wire


class TestWirePortCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 予約ポートでない範囲の値は ok が True で problems が空になる
    def test_run_ok_without_problems(self):
        result = wire.run({"port": 8080})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 1〜1023 の予約ポートは ok が True のまま警告が一件入る
    def test_run_reserved_port_warns(self):
        result = wire.run({"port": 80})
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("予約ポート", result["problems"][0])

    # 境界: 下限 1 は予約ポートとして ok が True になる
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"port": 1})
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 予約ポートの上限 1023 は警告あり、1024 は警告なしになる
    def test_run_well_known_boundary(self):
        self.assertEqual(len(wire.run({"port": 1023})["problems"]), 1)
        self.assertEqual(wire.run({"port": 1024}), {"ok": True, "problems": []})

    # 境界: 上限 65535 は ok が True で問題が無い
    def test_run_upper_bound_is_ok(self):
        self.assertEqual(wire.run({"port": 65535}), {"ok": True, "problems": []})

    # 範囲外: 0 は ok が False になり、範囲の説明が一件入る
    def test_run_zero_is_out_of_range(self):
        result = wire.run({"port": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 65536 は ok が False になる
    def test_run_above_max_is_out_of_range(self):
        result = wire.run({"port": 65536})
        self.assertFalse(result["ok"])
        self.assertIn("65535", result["problems"][0])

    # 範囲外: 負の値も ok が False になる
    def test_run_negative_is_out_of_range(self):
        self.assertFalse(wire.run({"port": -1})["ok"])

    # 省略: params を省略すると空の dict とみなされ、port が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（port）が無い時は ValueError にする
    def test_run_missing_port_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 80})

    # 型が違う時（文字列・float・None）は ValueError にする
    def test_run_non_int_port_raises_value_error(self):
        for bad in ("80", 80.0, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"port": bad})

    # 型が違う時（bool）は整数の型違いとして ValueError にする
    def test_run_bool_port_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"port": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([80])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda port: [port]):
            out = wire.run({"port": 80})
        self.assertEqual(out, {"result": [80]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"port": 80}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_port_check_op")


if __name__ == "__main__":
    unittest.main()
