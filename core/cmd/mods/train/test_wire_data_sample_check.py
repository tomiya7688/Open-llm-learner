# wire_data_sample_check の試験（unittest）。正常系（見本あり・見本なし）、境界（0 件・1 件）、負の件数、必須キー欠落、省略、型違い（文字列・小数・None・bool）、params の型違い（list・None）、非 dict の結果の包み、dict の結果の素通し、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_sample_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["見本が 1 件以上なら ok が True で problems が空になることを確かめる","見本が 0 件なら ok が False で「見本がない」が入ることを確かめる","負の件数で neo 側の ValueError になることを確かめる","必須キー（n）が無い時と省略の時に ValueError になることを確かめる","型が違う時（文字列・小数・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","関数の戻り値が dict の時はそのまま返ることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_sample_check as wire


class TestWireDataSampleCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 見本が 1 件以上なら ok が True で problems が空になる
    def test_run_ok_when_samples_present(self):
        result = wire.run({"n": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 見本がちょうど 1 件でも ok が True になる
    def test_run_boundary_one_sample_is_ok(self):
        result = wire.run({"n": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 見本が 0 件なら ok が False で「見本がない」の一件になる
    def test_run_zero_samples_reports_problem(self):
        result = wire.run({"n": 0})
        self.assertEqual(result, {"ok": False, "problems": ["見本がない"]})

    # 範囲外: 負の件数は neo 側の ValueError がそのまま出る
    def test_run_negative_samples_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"n": -1})

    # 省略: params を省略すると空の dict とみなされ、n が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（n）が無い時は ValueError にする
    def test_run_missing_n_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 型違い: n が bool（True・False）の時は ValueError にする
    def test_run_bool_n_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"n": bad})

    # 型違い: n が文字列・小数・None の時は ValueError にする
    def test_run_non_int_n_raises_value_error(self):
        for bad in ("3", 1.0, None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"n": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"n": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda n: True):
            out = wire.run({"n": 1})
        self.assertEqual(out, {"result": True})

    # 戻り値が dict の時はそのまま返す（neo の戻り値を差し替えて確かめる）
    def test_run_returns_dict_result_as_is(self):
        sentinel = {"ok": True, "problems": [], "extra": 1}
        with mock.patch.object(wire, "_TARGET", lambda n: sentinel):
            out = wire.run({"n": 1})
        self.assertIs(out, sentinel)

    # 余分なキーは無視され、neo へは n だけが渡る
    def test_run_ignores_extra_keys(self):
        result = wire.run({"n": 2, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"n": 0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_sample_check_op")


if __name__ == "__main__":
    unittest.main()
