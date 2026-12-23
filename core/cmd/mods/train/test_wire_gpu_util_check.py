# wire_gpu_util_check の試験（unittest）。正常系（混雑なし・混雑あり）、境界（89/90、0/100）、範囲外（-1・101）、必須キー欠落、型違い（bool・str・float）、int の float 受け入れ、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_gpu_util_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["混雑していない時に ok が True で problems が空になることを確かめる","混雑（90 以上）の時に ok が False で「GPU が混雑」が入ることを確かめる","境界値 89 と 90 の判定を確かめる","範囲外（-1・101）の時に neo 側の ValueError になることを確かめる","必須キー（util）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・float）に ValueError になることを確かめる","int を float 引数として受け入れることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_gpu_util_check as wire


class TestWireGpuUtilCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 使用率が 0 の時は問題が無く ok が True になる
    def test_run_ok_when_utilization_zero(self):
        result = wire.run({"util": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 使用率 89 は混雑の水準（90 以上）未満なので ok が True になる
    def test_run_ok_at_89(self):
        result = wire.run({"util": 89})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 使用率 90 は混雑の水準なので ok が False で「GPU が混雑」が入る
    def test_run_congested_at_90(self):
        result = wire.run({"util": 90})
        self.assertEqual(result, {"ok": False, "problems": ["GPU が混雑"]})

    # 境界: 使用率 100 は範囲内の上限として混雑と判定される
    def test_run_congested_at_100(self):
        result = wire.run({"util": 100})
        self.assertEqual(result, {"ok": False, "problems": ["GPU が混雑"]})

    # 範囲外: 使用率が負の時は neo 側の ValueError になる
    def test_run_negative_util_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"util": -1})

    # 範囲外: 使用率が 101 の時は neo 側の ValueError になる
    def test_run_over_100_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"util": 101})

    # 省略: params を省略すると空の dict とみなされ、util が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（util）が無い時は ValueError にする
    def test_run_missing_util_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 50})

    # 型違い: bool は int として扱わず ValueError にする（True は 1 とみなさない）
    def test_run_bool_util_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"util": bad})

    # 型違い: 文字列・None・リストは ValueError にする
    def test_run_non_numeric_util_raises_value_error(self):
        for bad in ("50", None, [50]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"util": bad})

    # 型違い: float の使用率は neo 側が int を要求するので、型違いとして ValueError にする
    def test_run_float_util_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"util": 50.0})

    # float の引数には int を受け入れ、float に変換して渡す（差し替えた関数で確かめる）
    def test_run_accepts_int_for_float_slot(self):
        def fake(ratio: float) -> dict:
            return {"ratio": ratio}

        with mock.patch.object(wire, "_TARGET", fake):
            out = wire.run({"ratio": 3})
        self.assertEqual(out, {"ratio": 3.0})
        self.assertIsInstance(out["ratio"], float)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"util": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda util: 42):
            out = wire.run({"util": 10})
        self.assertEqual(out, {"result": 42})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"util": 95}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_gpu_util_check_op")


if __name__ == "__main__":
    unittest.main()
