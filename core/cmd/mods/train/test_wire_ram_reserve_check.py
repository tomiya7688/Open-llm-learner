# wire_ram_reserve_check の試験（unittest）。正常系（余裕あり・境界）、範囲外（残す量が全体を超える）、int の受け付け、必須キー欠落、型違い（bool・文字列）、NaN・無限大・負の値・全体の値の不正（neo 側の ValueError）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_ram_reserve_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["残す量が全体の範囲内なら ok が True で problems が空になることを確かめる","残す量が全体と等しい時と 0 の時が境界として ok になることを確かめる","残す量が全体を超える時に ok が False で problems が一件になることを確かめる","int の値を float の引数として受け付けることを確かめる","必須キー（reserve_gb・total_gb）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","NaN・無限大・負の残す量・0 以下の全体に neo 側の ValueError が出ることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_ram_reserve_check as wire


class TestWireRamReserveCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 残す量が全体の範囲内なら ok が True で problems が空になる
    def test_run_ok_when_reserve_fits(self):
        result = wire.run({"reserve_gb": 4.0, "total_gb": 16.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 残す量が全体と等しい時は範囲内として ok が True になる
    def test_run_ok_when_reserve_equals_total(self):
        result = wire.run({"reserve_gb": 16.0, "total_gb": 16.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 残す量が 0 の時は ok が True になる
    def test_run_ok_when_reserve_is_zero(self):
        result = wire.run({"reserve_gb": 0.0, "total_gb": 8.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 残す量が全体を超える時は ok が False で、問題が一件になる
    def test_run_reports_problem_when_reserve_exceeds_total(self):
        result = wire.run({"reserve_gb": 20.0, "total_gb": 16.0})
        self.assertEqual(result, {"ok": False, "problems": ["残す RAM が多すぎる"]})

    # 型の受け付け: int の値は float の引数として受け付け、float と同じ結果になる
    def test_run_accepts_int_for_float_slots(self):
        as_int = wire.run({"reserve_gb": 4, "total_gb": 16})
        as_float = wire.run({"reserve_gb": 4.0, "total_gb": 16.0})
        self.assertEqual(as_int, as_float)

    # 必須キー（reserve_gb）が無い時は ValueError にする
    def test_run_missing_reserve_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total_gb": 16.0})

    # 必須キー（total_gb）が無い時は ValueError にする
    def test_run_missing_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"reserve_gb": 4.0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: bool は数値として受け付けず ValueError にする（残す量・全体の両方）
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"reserve_gb": True, "total_gb": 16.0})
        with self.assertRaises(ValueError):
            wire.run({"reserve_gb": 4.0, "total_gb": False})

    # 型違い: 文字列や None は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("4", None, [4.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"reserve_gb": bad, "total_gb": 16.0})

    # 値の不正: NaN と無限大は neo 側の ValueError がそのまま出る
    def test_run_nan_or_inf_raises_value_error(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"reserve_gb": bad, "total_gb": 16.0})

    # 値の不正: 残す量が負、または全体が 0 以下の時は neo 側の ValueError が出る
    def test_run_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"reserve_gb": -1.0, "total_gb": 16.0})
        with self.assertRaises(ValueError):
            wire.run({"reserve_gb": 4.0, "total_gb": 0.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([4.0, 16.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda reserve_gb, total_gb: True):
            out = wire.run({"reserve_gb": 4.0, "total_gb": 16.0})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、必須キーだけで結果が決まる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"reserve_gb": 4.0, "total_gb": 16.0, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"reserve_gb": 20, "total_gb": 16}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_ram_reserve_check_op")


if __name__ == "__main__":
    unittest.main()
