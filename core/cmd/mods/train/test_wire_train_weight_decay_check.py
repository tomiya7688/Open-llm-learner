# wire_train_weight_decay_check の試験（unittest）。正常系（範囲内・境界）、範囲外（問題あり）、int の受け入れ、bool・文字列・None の型違い、必須キー欠落、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_weight_decay_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（0.0 以上 0.5 以下）の時に ok が True で problems が空になることを確かめる","境界値 0.0 と 0.5 が範囲内になることを確かめる","範囲外の時に ok が False で問題が一件になることを確かめる","int の 0 が float の枠に受け入れられることを確かめる","bool・文字列・None が型違いで ValueError になることを確かめる","decay が無い時に ValueError になることを確かめる","params を省略すると ValueError（decay が無いため）になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_train_weight_decay_check as wire


class TestWireTrainWeightDecayCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の減衰なら ok が True で problems が空になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"decay": 0.25})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.0 と 0.5 はどちらも範囲内として ok になる
    def test_run_boundaries_are_ok(self):
        for value in (0.0, 0.5):
            with self.subTest(value=value):
                self.assertEqual(wire.run({"decay": value})["ok"], True)

    # 範囲外: 0.5 を超えると ok が False で問題が一件になる
    def test_run_above_range_reports_one_problem(self):
        result = wire.run({"decay": 0.9})
        self.assertEqual(result["ok"], False)
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負の値も問題として報告される
    def test_run_negative_reports_problem(self):
        result = wire.run({"decay": -0.1})
        self.assertEqual(result["ok"], False)
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: NaN は比較が偽になるため、範囲外として問題にする
    def test_run_nan_reports_problem(self):
        result = wire.run({"decay": float("nan")})
        self.assertEqual(result["ok"], False)

    # int の 0 は float の枠に受け入れられ、範囲内として ok になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"decay": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 型違い: bool は数として扱わず ValueError にする（True と False の両方）
    def test_run_rejects_bool(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"decay": bad})

    # 型違い: 文字列・None・リストは ValueError にする
    def test_run_rejects_non_numeric_types(self):
        for bad in ("0.1", None, [0.1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"decay": bad})

    # 必須キー（decay）が無い時は ValueError にする
    def test_run_missing_decay_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.1})

    # 省略: params を省略すると空の dict とみなされ、decay が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.1])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは無視され、decay だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"decay": 0.1, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo 関数の代わりに差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda decay: True):
            out = wire.run({"decay": 0.1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"decay": 0.9}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_weight_decay_check_op")


if __name__ == "__main__":
    unittest.main()
