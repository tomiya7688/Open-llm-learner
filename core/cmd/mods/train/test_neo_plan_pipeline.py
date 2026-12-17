# neo_plan_pipeline の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_plan_pipeline import run_plan


# 試験で共通に使う設定と引数。層は 3 つ、VRAM は 120、RAM は 60。
def _base_args():
    config = {"tier": "gpu_low", "layers": "M W G"}
    return {
        "config": config,
        "layer_bytes": [100, 50, 80],
        "vram_bytes": 120,
        "ram_bytes": 60,
        "use_sequence": [0, 1, 2],
        "vram_slots": 2,
        "windows": [(9, 0, 10, 0)],
        "step_seconds": 30,
    }


# {"責務":{"RunPlanTest":"run_plan の正常な計画、問題の報告、空の入力、不正な入力を確かめる"},
#  "処理":["正常な入力で配置・追い出し・枠・歩数が揃うことを確かめる","層構成の問題で ok が False と、その他の結果が None になることを確かめる","空の使用順と空の枠で、空の結果と歩数 0 になることを確かめる","不正な型と値が例外になることを確かめる"]}
class RunPlanTest(unittest.TestCase):
    # 正常: 層・使用順・枠・秒数が正しければ、すべての結果がそろう
    def test_valid_input_gives_full_plan(self):
        result = run_plan(**_base_args())
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["placement"], {"vram": [0], "ram": [1], "storage": [2]})
        self.assertEqual(
            result["offload"],
            [
                {"step": 0, "action": "load", "layer": 0},
                {"step": 1, "action": "load", "layer": 1},
                {"step": 2, "action": "evict", "layer": 0},
                {"step": 2, "action": "load", "layer": 2},
            ],
        )
        self.assertEqual(
            result["windows"],
            [{"start_min": 540, "end_min": 600, "crosses_midnight": False, "minutes": 60}],
        )
        # 60 分 × 60 秒 ÷ 30 秒 = 120 歩
        self.assertEqual(result["budget"], {"total_minutes": 60, "steps": 120})

    # 正常: 設定は既定値で補われ、引数の辞書は変わらない
    def test_config_is_normalized_and_not_mutated(self):
        args = _base_args()
        result = run_plan(**args)
        self.assertEqual(args["config"], {"tier": "gpu_low", "layers": "M W G"})
        self.assertEqual(result["config"]["mode"], "idle")
        self.assertEqual(result["config"]["cpu_count"], 4)

    # 問題: 層構成が不正なら ok が False で、配置以外の結果は None
    def test_bad_layers_gives_problems_only(self):
        args = _base_args()
        args["config"] = {"tier": "gpu_low", "layers": "M X G"}
        result = run_plan(**args)
        self.assertFalse(result["ok"])
        self.assertTrue(len(result["problems"]) >= 1)
        self.assertIsNone(result["placement"])
        self.assertIsNone(result["offload"])
        self.assertIsNone(result["windows"])
        self.assertIsNone(result["budget"])

    # 問題: 層の数と layer_bytes の数が違えば ok が False
    def test_layer_count_mismatch_gives_problem(self):
        args = _base_args()
        args["layer_bytes"] = [100, 50]
        result = run_plan(**args)
        self.assertFalse(result["ok"])
        self.assertIsNone(result["offload"])

    # 空: 使用順と時間帯が空なら、空の結果と歩数 0 になる
    def test_empty_sequence_and_windows(self):
        args = _base_args()
        args["config"] = {"tier": "cpu_only", "layers": "G"}
        args["layer_bytes"] = [10]
        args["use_sequence"] = []
        args["windows"] = []
        result = run_plan(**args)
        self.assertTrue(result["ok"])
        self.assertEqual(result["offload"], [])
        self.assertEqual(result["windows"], [])
        self.assertEqual(result["budget"], {"total_minutes": 0, "steps": 0})
        self.assertEqual(result["placement"], {"vram": [0], "ram": [], "storage": []})

    # 不正: 設定が辞書でなければ TypeError
    def test_config_not_dict_raises_type_error(self):
        args = _base_args()
        args["config"] = "gpu_low"
        with self.assertRaises(TypeError):
            run_plan(**args)

    # 不正: 設定に許さない鍵があれば ValueError
    def test_unknown_config_key_raises_value_error(self):
        args = _base_args()
        args["config"] = {"tier": "gpu_low", "layers": "G", "extra": 1}
        with self.assertRaises(ValueError):
            run_plan(**args)

    # 不正: tier が 4 種以外なら ValueError（build_plan が検査する）
    def test_unknown_tier_raises_value_error(self):
        args = _base_args()
        args["config"] = {"tier": "gpu_ultra", "layers": "M W G"}
        with self.assertRaises(ValueError):
            run_plan(**args)

    # 不正: layer_bytes が配列でなければ TypeError
    def test_layer_bytes_not_list_raises_type_error(self):
        args = _base_args()
        args["layer_bytes"] = (100, 50, 80)
        with self.assertRaises(TypeError):
            run_plan(**args)

    # 不正: 枠の数が 0 なら ValueError（ok が False でも検査する）
    def test_zero_vram_slots_raises_value_error(self):
        args = _base_args()
        args["config"] = {"tier": "gpu_low", "layers": "M X G"}
        args["vram_slots"] = 0
        with self.assertRaises(ValueError):
            run_plan(**args)

    # 不正: 秒数が 0 以下なら ValueError
    def test_non_positive_step_seconds_raises_value_error(self):
        args = _base_args()
        args["step_seconds"] = 0
        with self.assertRaises(ValueError):
            run_plan(**args)

    # 不正: 時間帯の時が範囲外なら ValueError
    def test_out_of_range_window_raises_value_error(self):
        args = _base_args()
        args["windows"] = [(25, 0, 10, 0)]
        with self.assertRaises(ValueError):
            run_plan(**args)

    # 不正: vram_bytes が整数でなければ TypeError（bool も不可）
    def test_bool_vram_bytes_raises_type_error(self):
        args = _base_args()
        args["vram_bytes"] = True
        with self.assertRaises(TypeError):
            run_plan(**args)


if __name__ == "__main__":
    unittest.main()
