# wire_eta_hours_check の試験（unittest）。正常系（問題なし・問題あり）、境界（240 時間ちょうど・0）、int の受け付け、型違い（bool・文字列・None）、値の範囲外（負・NaN・無限大）、必須キー欠落、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eta_hours_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["240 時間以下なら問題なしの dict になることを確かめる","240 時間を超えると「残り時間が長すぎる」の問題になることを確かめる","int の値を受け付けることを確かめる","bool・文字列・None は ValueError になることを確かめる","負・NaN・無限大は neo 側の ValueError になることを確かめる","hours が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_eta_hours_check as wire


class TestWireEtaHoursCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 残り時間が短い（10 時間）なら問題なしの dict を返す
    def test_run_ok_for_short_eta(self):
        result = wire.run({"hours": 10.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 240 時間ちょうどは上限以下なので問題なし
    def test_run_ok_at_upper_boundary(self):
        result = wire.run({"hours": 240.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 240 時間を超えると「残り時間が長すぎる」の問題を一件返す
    def test_run_reports_problem_above_limit(self):
        result = wire.run({"hours": 240.5})
        self.assertEqual(result, {"ok": False, "problems": ["残り時間が長すぎる"]})

    # 境界: 0 時間は有効な値なので問題なし
    def test_run_ok_at_zero(self):
        result = wire.run({"hours": 0.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # int の値（240 時間ちょうど）も float の引数として受け付ける
    def test_run_accepts_int_hours(self):
        result = wire.run({"hours": 240})
        self.assertEqual(result, {"ok": True, "problems": []})

    # int の値が上限を超える時も、問題として返す
    def test_run_int_above_limit_reports_problem(self):
        result = wire.run({"hours": 1000})
        self.assertEqual(result, {"ok": False, "problems": ["残り時間が長すぎる"]})

    # 型が違う時（bool）は ValueError にする（数値として扱わない）
    def test_run_bool_hours_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hours": bad})

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_numeric_hours_raises_value_error(self):
        for bad in ("10", None, [10]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hours": bad})

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_hours_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"hours": -1.0})

    # 範囲外: NaN と無限大は neo 側の ValueError がそのまま出る
    def test_run_non_finite_hours_raises_value_error(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hours": bad})

    # 必須キー（hours）が無い時は ValueError にする
    def test_run_missing_hours_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 10.0})

    # 省略: params を省略すると空の dict とみなされ、hours が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"hours": 10.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda hours: True):
            out = wire.run({"hours": 10.0})
        self.assertEqual(out, {"result": True})

    # 余分なキーは読まれず、hours だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"hours": 10.0, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"hours": 300.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eta_hours_check_op")


if __name__ == "__main__":
    unittest.main()
