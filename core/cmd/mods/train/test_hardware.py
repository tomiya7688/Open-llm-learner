# 機器判定（hardware.py・U398）の試験。大きな実学習は走らせない。
# {"責務":{"module":"detect の形、概算の増え方、check_fits の境界と RAM 判定、hardware_check op と train の拒否・上書き"}}
import os
import tempfile
import unittest

import hardware
import presets
import trainer

MIB = 2**20


class HardwareTest(unittest.TestCase):
    # {"責務":{"test_detect_returns_dict_shape":"detect が 4 つのキー（空きストレージを含む）の辞書を返す"}}
    def test_detect_returns_dict_shape(self):
        hw = hardware.detect()
        self.assertEqual(set(hw), {"ram_bytes", "cores", "vram_bytes", "storage_free_bytes"})
        self.assertIsNone(hw["storage_free_bytes"])  # 場所を指定しなければ未測定
        self.assertGreaterEqual(hw["vram_bytes"], 0)
        self.assertTrue(hw["ram_bytes"] is None or hw["ram_bytes"] > 0)

    # {"責務":{"test_estimate_grows_with_d_model":"d_model を大きくすると概算が増える"}}
    def test_estimate_grows_with_d_model(self):
        small = hardware.estimate_train_bytes({"d_model": 64, "n_layer": 2, "context": 64, "batch_size": 16})
        big = hardware.estimate_train_bytes({"d_model": 256, "n_layer": 2, "context": 64, "batch_size": 16})
        self.assertGreater(big, small)

    # {"責務":{"test_check_fits_small_and_huge":"小さい設定は入り、巨大な設定は理由つきで入らない"}}
    def test_check_fits_small_and_huge(self):
        hw = {"ram_bytes": 8 * 1024 * MIB, "cores": 4, "vram_bytes": 0}
        self.assertEqual(hardware.check_fits({"d_model": 64, "n_layer": 2}, hw), (True, None))
        ok, reason = hardware.check_fits({"d_model": 8192, "n_layer": 48, "context": 1024, "batch_size": 64}, hw)
        self.assertFalse(ok)
        self.assertIn("RAM", reason)

    # {"責務":{"test_check_fits_margin_boundary":"必要量がちょうど avail×margin なら入り、1 バイト足りないと入らない"}}
    def test_check_fits_margin_boundary(self):
        cfg = {"d_model": 64, "n_layer": 2}
        need = hardware.estimate_train_bytes(cfg)
        self.assertTrue(hardware.check_fits(cfg, {"ram_bytes": need * 2, "vram_bytes": 0}, margin=0.5)[0])
        self.assertFalse(hardware.check_fits(cfg, {"ram_bytes": need * 2 - 2, "vram_bytes": 0}, margin=0.5)[0])

    # {"責務":{"test_zero_vram_uses_ram":"VRAM が 0 なら RAM で判定し、VRAM があればそちらで判定する"}}
    def test_zero_vram_uses_ram(self):
        cfg = {"d_model": 64, "n_layer": 2}
        need = hardware.estimate_train_bytes(cfg)
        self.assertTrue(hardware.check_fits(cfg, {"ram_bytes": need * 10, "vram_bytes": 0})[0])
        ok, reason = hardware.check_fits(cfg, {"ram_bytes": need * 10, "vram_bytes": need})
        self.assertFalse(ok)
        self.assertIn("VRAM", reason)

    # {"責務":{"test_hardware_check_op_does_not_train":"op は結果を返すだけで、out_dir を作らない"}}
    def test_hardware_check_op_does_not_train(self):
        self.assertIn("hardware_check", trainer.OPS)
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "out")
            res = trainer.OPS["hardware_check"]({"dataset": os.path.join(tmp, "none.txt"), "out_dir": out})
            self.assertFalse(os.path.exists(out))
        self.assertEqual(set(res), {"fits", "reason", "hardware", "estimate_bytes", "alternatives"})
        self.assertIsInstance(res["fits"], bool)

    # {"責務":{"test_train_rejects_unless_skipped":"入らない時 train は InputError で拒否し、skip_hardware_check で通過する"}}
    def test_train_rejects_unless_skipped(self):
        tiny = {"ram_bytes": 1024, "cores": 1, "vram_bytes": 0}
        orig = hardware.detect
        hardware.detect = lambda: tiny
        try:
            with tempfile.TemporaryDirectory() as tmp:
                req = {"dataset": os.path.join(tmp, "none.txt"), "out_dir": os.path.join(tmp, "o")}
                with self.assertRaisesRegex(trainer.InputError, "RAM"):
                    trainer.train(req)
                # 上書きすると検査を通り、後続（データ読込）で別の誤りになる
                try:
                    trainer.train(dict(req, skip_hardware_check=True))
                except trainer.InputError as e:
                    self.assertNotIn("収まりません", str(e))
                except Exception as e:  # データが無いための別の失敗は許す
                    self.assertNotIn("収まりません", str(e))
        finally:
            hardware.detect = orig

    # {"責務":{"test_alternatives_lists_smaller_presets":"小さい RAM では size-large を外し、size-small を候補にする"}}
    def test_alternatives_lists_smaller_presets(self):
        hw = {"ram_bytes": 64 * MIB, "cores": 2, "vram_bytes": 0}
        ids = hardware.alternatives({}, hw)
        self.assertIn("size-small", ids)
        self.assertNotIn("size-large", ids)


if __name__ == "__main__":
    unittest.main()
