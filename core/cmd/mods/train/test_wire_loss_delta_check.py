# wire_loss_delta_check の試験（unittest）。正常系（急変なし・急変あり）、境界（差がちょうど 0.5）、int の受け入れ、必須キー欠落、型違い（文字列・None・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_loss_delta_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["差が 0.5 以下なら ok が True になることを確かめる","差が 0.5 を超えたら ok が False と急変の説明になることを確かめる","差がちょうど 0.5 は正常とみなすことを確かめる","int を float の引数に渡せることを確かめる","必須キー（before・after）が無い時に ValueError になることを確かめる","型が違う時（文字列・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_loss_delta_check as wire


class TestWireLossDeltaCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 差が小さければ ok が True で problems は空になる
    def test_run_returns_ok_when_delta_small(self):
        result = wire.run({"before": 1.0, "after": 1.2})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 差が 0.5 を超えると ok が False で急変の説明が一件入る
    def test_run_reports_sudden_change(self):
        result = wire.run({"before": 1.0, "after": 2.0})
        self.assertEqual(result, {"ok": False, "problems": ["損失の急変"]})

    # 境界: 差がちょうど 0.5 は正常とみなす
    def test_run_boundary_delta_is_ok(self):
        result = wire.run({"before": 1.0, "after": 1.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 差が負方向に 0.5 を超えると急変として扱う（絶対値で判定する）
    def test_run_negative_delta_uses_absolute_value(self):
        result = wire.run({"before": 2.0, "after": 1.0})
        self.assertEqual(result, {"ok": False, "problems": ["損失の急変"]})

    # 型: float の引数に int を渡せる（数値として同じ扱い）
    def test_run_accepts_int_for_float_slots(self):
        result = wire.run({"before": 1, "after": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、before が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（before）が無い時は ValueError にする
    def test_run_missing_before_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"after": 1.0})

    # 必須キー（after）が無い時は ValueError にする
    def test_run_missing_after_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"before": 1.0})

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"before": bad, "after": 1.0})
                with self.assertRaises(ValueError):
                    wire.run({"before": 1.0, "after": bad})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"before": bad, "after": 1.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.0, 2.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda before, after: True):
            out = wire.run({"before": 1.0, "after": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"before": 1.0, "after": 3.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_loss_delta_check_op")


if __name__ == "__main__":
    unittest.main()
