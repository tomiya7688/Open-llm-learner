# wire_vram_reserve_check の試験（unittest）。正常系（収まる・境界・int の受け入れ）、範囲外（予約が空きを超える）、必須キー欠落、型違い（bool・文字列・None）、負・非有限の値、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_vram_reserve_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["予約が空き以下の時に ok が True で problems が空になることを確かめる","予約が空きを超える時に ok が False と問題の一覧になることを確かめる","予約量と空き量が等しい時は収まると判定されることを確かめる","float の枠に int を渡した時に受け入れられることを確かめる","必須キー（reserve_gb・free_gb）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","負・nan・inf の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_vram_reserve_check as wire


class TestWireVramReserveCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 予約が空き以下なら ok が True で problems が空になる
    def test_run_ok_when_reserve_fits(self):
        result = wire.run({"reserve_gb": 4.0, "free_gb": 8.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 予約が空きを超えると ok が False で「予約が空きを超える」の問題が入る
    def test_run_problem_when_reserve_exceeds_free(self):
        result = wire.run({"reserve_gb": 10.0, "free_gb": 8.0})
        self.assertEqual(result, {"ok": False, "problems": ["予約が空きを超える"]})

    # 境界: 予約量と空き量が等しい時は収まると判定される
    def test_run_boundary_equal_is_ok(self):
        result = wire.run({"reserve_gb": 8.0, "free_gb": 8.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: float の枠に int を渡しても受け入れられる
    def test_run_accepts_int_for_float_slots(self):
        result = wire.run({"reserve_gb": 2, "free_gb": 16})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 余分なキーがあっても必要な引数だけを使い、エラーにしない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"reserve_gb": 1.0, "free_gb": 2.0, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（reserve_gb）が無い時は ValueError にする
    def test_run_missing_reserve_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"free_gb": 8.0})

    # 必須キー（free_gb）が無い時は ValueError にする
    def test_run_missing_free_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"reserve_gb": 4.0})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"reserve_gb": True, "free_gb": 8.0})
        with self.assertRaises(ValueError):
            wire.run({"reserve_gb": 4.0, "free_gb": False})

    # 型が違う時（文字列・None）は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("4", None, [4.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"reserve_gb": bad, "free_gb": 8.0})

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"reserve_gb": -1.0, "free_gb": 8.0})

    # 範囲外: nan や inf は有限でないため neo 側の ValueError がそのまま出る
    def test_run_non_finite_raises_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"reserve_gb": bad, "free_gb": 8.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"reserve_gb": 1.0, "free_gb": 2.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda reserve_gb, free_gb: True):
            out = wire.run({"reserve_gb": 1.0, "free_gb": 2.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"reserve_gb": 10.0, "free_gb": 8.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_vram_reserve_check_op")


if __name__ == "__main__":
    unittest.main()
