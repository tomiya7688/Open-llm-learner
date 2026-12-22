# wire_gpu_mem_ratio_check の試験（unittest）。正常系（使用量が範囲内）、境界（0 と総量と総量超過）、範囲外（負の使用量・総量が 0）、必須キー欠落、型違い（float・bool・文字列）、int を float 枠に受け入れる包み、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_gpu_mem_ratio_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["使用量が範囲内で ok が True になることを確かめる","使用量が 0 と総量ちょうどの境界で ok が True になることを確かめる","使用量が総量を超える時と負の時に ok が False になり問題が一件入ることを確かめる","総量が 0 の時に ok が False になることを確かめる","必須キー（used_bytes・total_bytes）が無い時に ValueError になることを確かめる","型が違う時（float・bool・文字列）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_gpu_mem_ratio_check as wire


class TestWireGpuMemRatioCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 使用量が総量の範囲内なら ok が True で問題は空になる
    def test_run_ok_when_within_range(self):
        result = wire.run({"used_bytes": 512, "total_bytes": 1024})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 使用量が 0 の時は範囲内として ok が True になる
    def test_run_ok_when_used_is_zero(self):
        result = wire.run({"used_bytes": 0, "total_bytes": 1024})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 使用量が総量ちょうどの時は範囲内として ok が True になる
    def test_run_ok_when_used_equals_total(self):
        result = wire.run({"used_bytes": 1024, "total_bytes": 1024})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 使用量が総量を超える時は ok が False で問題が一件入る
    def test_run_not_ok_when_used_exceeds_total(self):
        result = wire.run({"used_bytes": 2048, "total_bytes": 1024})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 使用量が負の時は ok が False で問題が一件入る
    def test_run_not_ok_when_used_negative(self):
        result = wire.run({"used_bytes": -1, "total_bytes": 1024})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 総量が 0 の時は ok が False になる
    def test_run_not_ok_when_total_is_zero(self):
        result = wire.run({"used_bytes": 0, "total_bytes": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（used_bytes）が無い時は ValueError にする
    def test_run_missing_used_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total_bytes": 1024})

    # 必須キー（total_bytes）が無い時は ValueError にする
    def test_run_missing_total_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"used_bytes": 512})

    # 型が違う時（float・bool・文字列）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1.5, True, "512"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"used_bytes": bad, "total_bytes": 1024})

    # params が list や None の時は TypeError にする（省略とは区別する）
    def test_run_non_dict_params_raises_type_error(self):
        for bad in ([512, 1024], None):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（関数を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda used_bytes, total_bytes: True):
            out = wire.run({"used_bytes": 1, "total_bytes": 2})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"used_bytes": 2048, "total_bytes": 1024}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_gpu_mem_ratio_check_op")


if __name__ == "__main__":
    unittest.main()
