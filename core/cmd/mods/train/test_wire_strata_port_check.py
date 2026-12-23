# wire_strata_port_check の試験（unittest）。範囲内・境界（1024 と 65535）・範囲外（1023 と 65536）、必須キー欠落、型違い（str・float・bool）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_strata_port_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内のポート番号で ok が True になることを確かめる","境界の 1024 と 65535 が ok になることを確かめる","範囲外の 1023 と 65536 が ok で無くなり問題の説明が付くことを確かめる","port が無い時に ValueError になることを確かめる","port が int でない時（str・float・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると port が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_strata_port_check as wire


class TestWireStrataPortCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（8080）なら ok が True で problems が空の dict を返す
    def test_run_in_range_is_ok(self):
        result = wire.run({"port": 8080})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 1024 は許可される
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"port": 1024})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 65535 は許可される
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"port": 65535})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限の一つ下（1023）は ok が False になり、問題の説明が一件付く
    def test_run_below_lower_bound_reports_problem(self):
        result = wire.run({"port": 1023})
        self.assertEqual(result, {"ok": False, "problems": ["ポートが範囲外"]})

    # 範囲外: 上限の一つ上（65536）は ok が False になり、問題の説明が一件付く
    def test_run_above_upper_bound_reports_problem(self):
        result = wire.run({"port": 65536})
        self.assertEqual(result, {"ok": False, "problems": ["ポートが範囲外"]})

    # 範囲外: 負の値や 0 も ok が False になる
    def test_run_zero_and_negative_are_out_of_range(self):
        for bad in (0, -1):
            with self.subTest(bad=bad):
                result = wire.run({"port": bad})
                self.assertFalse(result["ok"])

    # 必須キー（port）が無い時は ValueError にする
    def test_run_missing_port_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 8080})

    # 型が違う時（str・float・bool）は ValueError にする。bool は int として扱わない
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("8080", 8080.0, True, False, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"port": bad})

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

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda port: True):
            out = wire.run({"port": 8080})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"port": 1023}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、port だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"port": 2000, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_strata_port_check_op")


if __name__ == "__main__":
    unittest.main()
