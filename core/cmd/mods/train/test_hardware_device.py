# 機器判定の対象機器（hardware.check_fits の target）の試験。cpu と gpu で空きの見方が変わること、省略時は従来と同じであること。
# {"責務":{"module":"target が cpu なら RAM、gpu なら VRAM を見ること、target 省略時の従来の判定との一致、不正な target の拒否"}}
import unittest

import hardware
import trainer

MIB = 2**20


class HardwareDeviceTest(unittest.TestCase):
    # {"責務":{"_fixtures":"必要量より RAM だけ足りない機器と、VRAM だけ足りない機器を返す"},"戻り値":{"need":"必要量","ram_small":"RAM だけ足りない機器","vram_small":"VRAM だけ足りない機器"}}
    def _fixtures(self):
        cfg = {"d_model": 64, "n_layer": 2}
        need = hardware.estimate_train_bytes(cfg)
        ram_small = {"ram_bytes": need // 2, "vram_bytes": need * 10}
        vram_small = {"ram_bytes": need * 10, "vram_bytes": need // 2}
        return cfg, need, ram_small, vram_small

    # {"責務":{"test_cpu_target_looks_at_ram":"cpu を対象にすると RAM を見る。VRAM が十分でも RAM が足りなければ入らない"}}
    def test_cpu_target_looks_at_ram(self):
        cfg, _, ram_small, _ = self._fixtures()
        ok, reason = hardware.check_fits(cfg, ram_small, target="cpu")
        self.assertFalse(ok)
        self.assertIn("RAM", reason)
        self.assertNotIn("VRAM", reason)

    # {"責務":{"test_gpu_target_looks_at_vram":"gpu を対象にすると VRAM を見る。RAM が十分でも VRAM が足りなければ入らない"}}
    def test_gpu_target_looks_at_vram(self):
        cfg, _, _, vram_small = self._fixtures()
        ok, reason = hardware.check_fits(cfg, vram_small, target="gpu")
        self.assertFalse(ok)
        self.assertIn("VRAM", reason)

    # {"責務":{"test_same_hardware_differs_by_target":"同じ機器でも cpu と gpu で結果が変わる（RAM だけ足りない機器は gpu なら入る）"}}
    def test_same_hardware_differs_by_target(self):
        cfg, _, ram_small, _ = self._fixtures()
        self.assertFalse(hardware.check_fits(cfg, ram_small, target="cpu")[0])
        self.assertTrue(hardware.check_fits(cfg, ram_small, target="gpu")[0])

    # {"責務":{"test_target_overrides_device_in_cfg":"target を指定すると cfg の device より target が優先される"}}
    def test_target_overrides_device_in_cfg(self):
        cfg, _, _, vram_small = self._fixtures()
        ok, reason = hardware.check_fits(dict(cfg, device="cpu"), vram_small, target="gpu")
        self.assertFalse(ok)
        self.assertIn("VRAM", reason)

    # {"責務":{"test_unreadable_gpu_does_not_stop":"gpu を対象にして VRAM が 0（読めない）なら止めない"}}
    def test_unreadable_gpu_does_not_stop(self):
        cfg, _, _, _ = self._fixtures()
        self.assertEqual(hardware.check_fits(cfg, {"ram_bytes": 1, "vram_bytes": 0}, target="gpu"), (True, None))

    # {"責務":{"test_omitted_target_matches_old_rule":"target 省略時は従来の判定と同じ結果になる（VRAM があり device が gpu なら VRAM、cpu か VRAM 無しなら RAM）"}}
    def test_omitted_target_matches_old_rule(self):
        cfg, need, ram_small, vram_small = self._fixtures()
        # 従来: VRAM > 0 かつ device が cpu でなければ VRAM、それ以外は RAM
        ok, reason = hardware.check_fits(dict(cfg, device="gpu"), vram_small)
        self.assertFalse(ok)
        self.assertIn("VRAM", reason)
        self.assertTrue(hardware.check_fits(dict(cfg, device="cpu"), vram_small)[0])
        # device が無い時は従来どおり VRAM を見るので、RAM 判定は device が cpu の時に起きる
        self.assertTrue(hardware.check_fits(cfg, ram_small)[0])
        self.assertFalse(hardware.check_fits(dict(cfg, device="cpu"), ram_small)[0])
        self.assertIn("RAM", hardware.check_fits(dict(cfg, device="cpu"), ram_small)[1])
        self.assertEqual(hardware.check_fits(cfg, {"ram_bytes": None, "vram_bytes": 0}), (True, None))

    # {"責務":{"test_omitted_equals_explicit_none":"target を None と明示した時と省略した時の結果が同じ（margin 指定の有無も含む）"}}
    def test_omitted_equals_explicit_none(self):
        cfg, need, ram_small, vram_small = self._fixtures()
        for hw in (ram_small, vram_small, {"ram_bytes": need * 10, "vram_bytes": 0}):
            for dev in ("cpu", "gpu", None):
                c = dict(cfg, device=dev) if dev else cfg
                self.assertEqual(hardware.check_fits(c, hw), hardware.check_fits(c, hw, target=None))
                self.assertEqual(hardware.check_fits(c, hw, 0.5), hardware.check_fits(c, hw, 0.5, target=None))

    # {"責務":{"test_invalid_target_is_rejected":"cpu・gpu・None 以外の target は InputError で拒否する"}}
    def test_invalid_target_is_rejected(self):
        cfg, _, ram_small, _ = self._fixtures()
        with self.assertRaisesRegex(trainer.InputError, "cpu か gpu"):
            hardware.check_fits(cfg, ram_small, target="tpu")


if __name__ == "__main__":
    unittest.main()
