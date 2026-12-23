# wire_sample_weight_check の試験（unittest）。正常系（範囲内）、範囲外（problems を返す）、境界（0 は範囲外、10 は範囲内）、int の受け入れ、bool の拒否、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_sample_weight_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の重みで ok が True と problems が空になることを確かめる","範囲外の重みで ok が False と problems の説明が返ることを確かめる","境界値（0 は範囲外、10 は範囲内）を確かめる","int の重みを float の引数として受け入れることを確かめる","bool の重みを ValueError にすることを確かめる","必須キー（weight）が無い時に ValueError になることを確かめる","型が違う時（文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_sample_weight_check as wire


class TestWireSampleWeightCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（1.5）なら ok が True で problems が空になる
    def test_run_returns_ok_for_in_range_weight(self):
        result = wire.run({"weight": 1.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 より小さい値は ok が False になり、説明が一件入る
    def test_run_reports_problem_for_negative_weight(self):
        result = wire.run({"weight": -1.0})
        self.assertEqual(result, {"ok": False, "problems": ["重みが範囲外"]})

    # 範囲外: 10 より大きい値は ok が False になる
    def test_run_reports_problem_for_large_weight(self):
        result = wire.run({"weight": 11.0})
        self.assertEqual(result, {"ok": False, "problems": ["重みが範囲外"]})

    # 境界: 0 は範囲外（0 より大きいことが条件）
    def test_run_zero_is_out_of_range(self):
        result = wire.run({"weight": 0.0})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["重みが範囲外"])

    # 境界: 10 は範囲内（10 以下が条件）
    def test_run_ten_is_in_range(self):
        result = wire.run({"weight": 10.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # int の重み（3）は float の引数として受け入れられ、範囲内として扱われる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"weight": 3})
        self.assertEqual(result, {"ok": True, "problems": []})

    # bool（True）は数値の型違いとして ValueError にする
    def test_run_bool_weight_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"weight": bad})

    # 必須キー（weight）が無い時は ValueError にする
    def test_run_missing_weight_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 省略: params を省略すると空の dict とみなされ、weight が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_numeric_weight_raises_value_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"weight": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"weight": 1.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda weight: True):
            out = wire.run({"weight": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"weight": 2.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_sample_weight_check_op")


if __name__ == "__main__":
    unittest.main()
