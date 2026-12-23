# wire_offload_need_check の試験（unittest）。正常系（足りる・足りないがオフロードで補える・補えない）、境界（必要量と空き量が等しい・整数の受け入れ）、範囲外（負・NaN・未知のオフロード方式）、必須キー欠落、型違い（bool・文字列・オフロードが str でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_offload_need_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["必要量が空き量以下なら ok が True で problems が空になることを確かめる","必要量が空き量を超え、オフロードが none なら問題が一件出ることを確かめる","必要量が空き量を超えても、オフロードが cpu・disk なら ok が True になることを確かめる","必要量と空き量が等しい時は足りるとみなすことを確かめる","整数の値を数値の枠で受け入れることを確かめる","必須キー（need_vram_gb・free_vram_gb・offload）が無い時に ValueError になることを確かめる","値の型が違う時（bool・文字列・offload が str でない）に ValueError になることを確かめる","値が負・NaN・未知のオフロード方式の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_offload_need_check as wire


class TestWireOffloadNeedCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空きが必要量以上なら問題なしで ok が True になる
    def test_run_ok_when_free_is_enough(self):
        result = wire.run({"need_vram_gb": 8.0, "free_vram_gb": 16.0, "offload": "none"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空きが足りず、オフロードが none なら問題が一件出て ok が False になる
    def test_run_reports_problem_when_short_without_offload(self):
        result = wire.run({"need_vram_gb": 24.0, "free_vram_gb": 8.0, "offload": "none"})
        self.assertEqual(result, {"ok": False, "problems": ["VRAM が足りない"]})

    # 範囲外: 空きが足りなくても、オフロードが cpu なら問題にしない
    def test_run_ok_when_short_but_cpu_offload(self):
        result = wire.run({"need_vram_gb": 24.0, "free_vram_gb": 8.0, "offload": "cpu"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空きが足りなくても、オフロードが disk なら問題にしない
    def test_run_ok_when_short_but_disk_offload(self):
        result = wire.run({"need_vram_gb": 24.0, "free_vram_gb": 8.0, "offload": "disk"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 必要量と空き量が等しい時は足りるとみなし、問題にしない
    def test_run_equal_need_and_free_is_ok(self):
        result = wire.run({"need_vram_gb": 12.0, "free_vram_gb": 12.0, "offload": "none"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 整数の値は数値の枠として受け入れられ、判定に使われる
    def test_run_accepts_int_values_for_float_slots(self):
        result = wire.run({"need_vram_gb": 10, "free_vram_gb": 4, "offload": "none"})
        self.assertEqual(result, {"ok": False, "problems": ["VRAM が足りない"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（need_vram_gb・free_vram_gb・offload）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        full = {"need_vram_gb": 1.0, "free_vram_gb": 1.0, "offload": "none"}
        for key in ("need_vram_gb", "free_vram_gb", "offload"):
            with self.subTest(missing=key):
                params = dict(full)
                del params[key]
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_for_numeric_slot_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"need_vram_gb": True, "free_vram_gb": 1.0, "offload": "none"})

    # 型が違う時（数値でない文字列）は ValueError にする
    def test_run_string_for_numeric_slot_raises_value_error(self):
        for bad in ("8", None, [8.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"need_vram_gb": bad, "free_vram_gb": 1.0, "offload": "none"})

    # 型が違う時（offload が str でない）は ValueError にする
    def test_run_non_str_offload_raises_value_error(self):
        for bad in (1, None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"need_vram_gb": 1.0, "free_vram_gb": 1.0, "offload": bad})

    # 範囲外: 負の値・NaN は neo 側の ValueError がそのまま出る
    def test_run_negative_or_nan_raises_value_error(self):
        for bad in (-1.0, float("nan")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"need_vram_gb": bad, "free_vram_gb": 1.0, "offload": "none"})

    # 範囲外: 未知のオフロード方式は neo 側の ValueError がそのまま出る
    def test_run_unknown_offload_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"need_vram_gb": 1.0, "free_vram_gb": 1.0, "offload": "tape"})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"need_vram_gb": 1.0, "free_vram_gb": 1.0, "offload": "none"}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda need_vram_gb, free_vram_gb, offload: True):
            out = wire.run({"need_vram_gb": 1.0, "free_vram_gb": 1.0, "offload": "none"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"need_vram_gb": 24.0, "free_vram_gb": 8.0, "offload": "none"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_offload_need_check_op")


if __name__ == "__main__":
    unittest.main()
