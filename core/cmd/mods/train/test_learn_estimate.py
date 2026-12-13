# 学習前の見積もり（U1301）の試験。資源の値は渡された辞書で与え、実機の資源には依存しない。大きな学習は走らせない。
# {"責務":{"module":"収まる・収まらない・境界、資源が取れない時（None）の安全側、勧める規則が小さいこと、推定の文言、目安の時間"}}
import unittest

import hardware
import learn_estimate as le

MIB = 2**20
GIB = 2**30

# 大きめの規模（size-large 相当）。規則を重ねると batch_size が変わる
BIG = {"arch": "transformer", "d_model": 512, "n_layer": 8, "n_head": 8, "context": 256,
       "steps": 3000, "batch_size": 16, "device": "cpu"}
# 小さい規模。境界の値を作りやすい
SMALL = {"arch": "gru", "d_model": 64, "n_layer": 1, "context": 64, "batch_size": 16,
         "steps": 10, "device": "cpu"}


# {"責務":{"_hw":"検出の結果の形の辞書を作る（資源の値は引数で与える）"},
#  "引数":{"ram":"RAM（バイト・None は取れない）","vram":"VRAM（バイト・None は取れない）","storage":"空きストレージ（バイト・None は取れない）"},
#  "戻り値":{"hw":"detect の結果と同じキーの辞書"}}
def _hw(ram=None, vram=0, storage=10 * GIB):
    return {"ram_bytes": ram, "vram_bytes": vram, "storage_free_bytes": storage}


class LearnEstimateTest(unittest.TestCase):
    # {"責務":{"test_enough_resources_fits":"資源が十分な時は収まると返し、推定の文言を含む"}}
    def test_enough_resources_fits(self):
        r = le.estimate_learn({"cfg": SMALL}, _hw(ram=8 * GIB))
        self.assertEqual(r["verdict"], "fits")
        self.assertTrue(r["fits"])
        self.assertIn("推定", r["reason"])
        self.assertIn("推定", r["note"])
        self.assertTrue(r["estimate"])

    # {"責務":{"test_short_ram_does_not_fit":"RAM が足りない時は収まらないと返す"}}
    def test_short_ram_does_not_fit(self):
        r = le.estimate_learn({"cfg": BIG}, _hw(ram=1 * MIB))
        self.assertEqual(r["verdict"], "not_fits")
        self.assertFalse(r["fits"])
        self.assertEqual(r["checks"]["ram_bytes"], "not_fits")
        self.assertIn("RAM", r["reason"])

    # {"責務":{"test_recommends_smaller_rule":"収まらない時に勧める規則は、要求より必要量が小さく、その規則で収まる"}}
    def test_recommends_smaller_rule(self):
        standard = hardware.estimate_train_bytes(le._apply_rule(BIG, le._find_rule("rule-standard")))
        quick = hardware.estimate_train_bytes(le._apply_rule(BIG, le._find_rule("rule-quick")))
        self.assertLess(quick, standard)
        # quick は収まり、standard は収まらない RAM の値（上限は両者の間）
        ram = int((quick + standard) / 2 / 0.8)
        r = le.estimate_learn({"cfg": BIG, "rule": "rule-standard"}, _hw(ram=ram))
        self.assertEqual(r["verdict"], "not_fits")
        self.assertEqual(r["recommended_rule"], "rule-quick")
        recommended = hardware.estimate_train_bytes(le._apply_rule(BIG, le._find_rule("rule-quick")))
        self.assertLess(recommended, standard)
        self.assertIn("rule-quick", r["reason"])

    # {"責務":{"test_no_smaller_rule_fits":"小さい規則でも収まらない時は勧める規則を出さず、規模を小さくするよう示す"}}
    def test_no_smaller_rule_fits(self):
        r = le.estimate_learn({"cfg": BIG, "rule": "rule-standard"}, _hw(ram=1 * MIB))
        self.assertIsNone(r["recommended_rule"])
        self.assertIn("規模の小さいプリセット", r["reason"])
        self.assertIn("推定", r["reason"])

    # {"責務":{"test_storage_short_is_not_fixed_by_rule":"ストレージが足りない時は規則を変えても直らないと示し、規則を勧めない"}}
    def test_storage_short_is_not_fixed_by_rule(self):
        r = le.estimate_learn({"cfg": BIG, "rule": "rule-standard"}, _hw(ram=8 * GIB, storage=1))
        self.assertEqual(r["checks"]["storage_bytes"], "not_fits")
        self.assertIsNone(r["recommended_rule"])
        self.assertIn("ストレージ", r["reason"])

    # {"責務":{"test_boundary_values":"必要量がちょうど上限に並ぶと境界、1 バイト余ると収まる、1 バイト足りないと収まらない"}}
    def test_boundary_values(self):
        mem = hardware.estimate_train_bytes(SMALL)
        # margin 0.5 の時、上限は利用可能量の半分
        at = le.estimate_learn({"cfg": SMALL}, _hw(ram=2 * mem), margin=0.5)
        self.assertEqual(at["checks"]["ram_bytes"], "boundary")
        self.assertEqual(at["verdict"], "boundary")
        self.assertTrue(at["fits"])
        room = le.estimate_learn({"cfg": SMALL}, _hw(ram=2 * mem + 2), margin=0.5)
        self.assertEqual(room["verdict"], "fits")
        short = le.estimate_learn({"cfg": SMALL}, _hw(ram=2 * mem - 2), margin=0.5)
        self.assertEqual(short["verdict"], "not_fits")
        self.assertFalse(short["fits"])

    # {"責務":{"test_unreadable_ram_is_unsafe":"RAM が読めない（None）時は収まらないと返す"}}
    def test_unreadable_ram_is_unsafe(self):
        r = le.estimate_learn({"cfg": SMALL}, _hw(ram=None))
        self.assertEqual(r["verdict"], "not_fits")
        self.assertFalse(r["fits"])
        self.assertIn("推定", r["reason"])

    # {"責務":{"test_unreadable_vram_on_gpu_is_unsafe":"VRAM が読めず機器が決まらない時は、安全側で収まらないと返す"}}
    def test_unreadable_vram_is_unsafe(self):
        r = le.estimate_learn({"cfg": {"d_model": 64, "n_layer": 1}}, _hw(ram=8 * GIB, vram=None))
        self.assertEqual(r["target"], "unknown")
        self.assertEqual(r["verdict"], "not_fits")
        self.assertIn("取れない", r["reason"])

    # {"責務":{"test_cpu_device_ignores_unreadable_vram":"CPU で学習するなら VRAM は要らないので、VRAM が読めなくても RAM で判定する"}}
    def test_cpu_device_ignores_unreadable_vram(self):
        r = le.estimate_learn({"cfg": SMALL}, _hw(ram=8 * GIB, vram=None))
        self.assertEqual(r["target"], "cpu")
        self.assertEqual(r["verdict"], "fits")

    # {"責務":{"test_unreadable_storage_is_unsafe":"空きストレージが読めない（None）時は収まらないと返す"}}
    def test_unreadable_storage_is_unsafe(self):
        r = le.estimate_learn({"cfg": SMALL}, _hw(ram=8 * GIB, storage=None))
        self.assertEqual(r["checks"]["storage_bytes"], "not_fits")
        self.assertFalse(r["fits"])

    # {"責務":{"test_no_resource_values_is_unsafe":"検出の辞書が空（すべて読めない）でも例外にせず、収まらないと返す"}}
    def test_no_resource_values_is_unsafe(self):
        r = le.estimate_learn({"cfg": SMALL}, {})
        self.assertEqual(r["verdict"], "not_fits")
        self.assertFalse(r["fits"])

    # {"責務":{"test_gpu_target_uses_vram":"GPU で学習する時は必要量を VRAM に当て、RAM には当てない"}}
    def test_gpu_target_uses_vram(self):
        cfg = dict(SMALL, device="gpu")
        mem = hardware.estimate_train_bytes(cfg)
        r = le.estimate_learn({"cfg": cfg}, _hw(ram=8 * GIB, vram=8 * GIB))
        self.assertEqual(r["target"], "gpu")
        self.assertEqual(r["need"]["vram_bytes"], mem)
        self.assertEqual(r["need"]["ram_bytes"], 0)
        self.assertEqual(r["verdict"], "fits")

    # {"責務":{"test_time_grows_with_steps_and_batch":"目安の時間は steps と batch_size が大きいほど長く、GPU は CPU より短い"}}
    def test_time_grows_with_steps_and_batch(self):
        quick = le.estimate_learn({"cfg": BIG, "rule": "rule-quick"}, _hw(ram=8 * GIB))
        careful = le.estimate_learn({"cfg": BIG, "rule": "rule-careful"}, _hw(ram=8 * GIB))
        self.assertGreater(careful["seconds"], quick["seconds"])
        self.assertIn("推定", careful["reason"])
        self.assertTrue(careful["time_text"])
        cpu = le.estimate_learn({"cfg": BIG}, _hw(ram=8 * GIB, vram=0))
        gpu = le.estimate_learn({"cfg": dict(BIG, device="gpu")}, _hw(ram=8 * GIB, vram=64 * GIB))
        self.assertLess(gpu["seconds"], cpu["seconds"])

    # {"責務":{"test_time_text_format":"目安の時間の文言は、短い時は「1 分未満」、長い時は時間で書く"}}
    def test_time_text_format(self):
        self.assertEqual(le._format_time(5), "1 分未満")
        self.assertEqual(le._format_time(600), "約 10 分")
        self.assertEqual(le._format_time(3600 * 3), "約 3.0 時間")

    # {"責務":{"test_unknown_rule_raises":"規則の id が無い時と、req が辞書でない時は ValueError にする"}}
    def test_unknown_rule_raises(self):
        with self.assertRaises(ValueError):
            le.estimate_learn({"cfg": SMALL, "rule": "rule-none"}, _hw(ram=8 * GIB))
        with self.assertRaises(ValueError):
            le.estimate_learn([], _hw(ram=8 * GIB))

    # {"責務":{"test_input_not_mutated":"見積もりは渡された学習設定を変えない"}}
    def test_input_not_mutated(self):
        cfg = dict(BIG)
        le.estimate_learn({"cfg": cfg, "rule": "rule-quick"}, _hw(ram=8 * GIB))
        self.assertEqual(cfg, BIG)


if __name__ == "__main__":
    unittest.main()
