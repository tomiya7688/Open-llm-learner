# 退避先の最小版（spill.py・U420）の試験。既定は無効、上限の強制、原子的な書き込み、専用フォルダだけの掃除、op の拒否を確かめる。
# {"責務":{"module":"open_spill・SpillArea・spill_check と trainer の spill_check op"}}
import os
import tempfile
import unittest
from unittest import mock

import spill
import trainer

GB = 2**30


class SpillTest(unittest.TestCase):
    # {"責務":{"test_default_is_disabled":"設定が無ければ退避は無効で、警告も出さない"}}
    def test_default_is_disabled(self):
        self.assertEqual(spill.open_spill({}), (None, []))

    # {"責務":{"test_missing_or_unwritable_dir_disables_with_warning":"退避先が無い・書けない・上限 0 の時は無効にして警告を返す"}}
    def test_missing_or_unwritable_dir_disables_with_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            area, w = spill.open_spill({"spill_dir": os.path.join(tmp, "none"), "spill_limit_bytes": 10})
            self.assertIsNone(area)
            self.assertEqual(len(w), 1)
            with mock.patch("os.access", return_value=False):
                area, w = spill.open_spill({"spill_dir": tmp, "spill_limit_bytes": 10})
            self.assertIsNone(area)
            self.assertIn("書けない", w[0])
            area, w = spill.open_spill({"spill_dir": tmp, "spill_limit_bytes": 0})
            self.assertIsNone(area)
            self.assertEqual(len(w), 1)
            self.assertEqual(os.listdir(tmp), [])

    # {"責務":{"test_bad_types_rejected":"型の誤りは警告ではなく失敗にする"}}
    def test_bad_types_rejected(self):
        for bad in ({"spill_dir": 3}, {"spill_limit_bytes": -1}, {"spill_limit_bytes": True}, {"spill_limit_bytes": "5"}):
            with self.assertRaises(spill.SpillError, msg=str(bad)):
                spill.open_spill(bad)

    # {"責務":{"test_limit_above_free_space_rejected":"上限が空き容量を超える時は始めずに拒否する"}}
    def test_limit_above_free_space_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(spill.SpillError):
                spill.open_spill({"spill_dir": tmp, "spill_limit_bytes": 2**62})

    # {"責務":{"test_put_get_roundtrip_and_replace":"書いて読み戻せ、同じ名前の置き換えは合計に二重に数えない"}}
    def test_put_get_roundtrip_and_replace(self):
        with tempfile.TemporaryDirectory() as tmp:
            area, _ = spill.open_spill({"spill_dir": tmp, "spill_limit_bytes": 10})
            area.put("opt.bin", b"12345678")
            self.assertEqual(area.get("opt.bin"), b"12345678")
            area.put("opt.bin", b"123456789")  # 置き換えで 9 バイト。8+9 と数えると失敗するはず
            self.assertEqual(area.used(), 9)
            self.assertEqual([n for n in os.listdir(area.root) if n.endswith(".tmp")], [])
            area.cleanup()

    # {"責務":{"test_over_limit_fails_and_keeps_old":"上限超過は失敗し、既存の退避は壊れず、新しいデータも黙って捨てない"}}
    def test_over_limit_fails_and_keeps_old(self):
        with tempfile.TemporaryDirectory() as tmp:
            area, _ = spill.open_spill({"spill_dir": tmp, "spill_limit_bytes": 10})
            area.put("a", b"123456")
            with self.assertRaises(spill.SpillError):
                area.put("b", b"12345")
            self.assertEqual(area.get("a"), b"123456")
            self.assertNotIn("b", area.sizes)
            with self.assertRaises(spill.SpillError):
                area.put("a", b"x" * 11)
            self.assertEqual(area.get("a"), b"123456")
            area.cleanup()

    # {"責務":{"test_unsafe_names_and_missing_get":"区切りや先頭のドットの名前、未退避の読み戻し、bytes 以外を拒否する"}}
    def test_unsafe_names_and_missing_get(self):
        with tempfile.TemporaryDirectory() as tmp:
            area, _ = spill.open_spill({"spill_dir": tmp, "spill_limit_bytes": 100})
            for name in ("../x", "a/b", ".hidden", "", spill.MARKER, 5):
                with self.assertRaises(spill.SpillError, msg=repr(name)):
                    area.put(name, b"x")
            with self.assertRaises(spill.SpillError):
                area.get("never")
            with self.assertRaises(spill.SpillError):
                area.put("ok", "text")
            area.cleanup()

    # {"責務":{"test_cleanup_removes_only_own_folder":"掃除は専用フォルダだけを消し、指定フォルダのほかのファイルと、見知らぬファイルのあるフォルダは残す"}}
    def test_cleanup_removes_only_own_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            other = os.path.join(tmp, "keep.txt")
            open(other, "w").close()
            with spill.open_spill({"spill_dir": tmp, "spill_limit_bytes": 100})[0] as area:
                area.put("a", b"x")
                root = area.root
            self.assertFalse(os.path.exists(root))
            self.assertTrue(os.path.exists(other))
            area2, _ = spill.open_spill({"spill_dir": tmp, "spill_limit_bytes": 100})
            stray = os.path.join(area2.root, "stray.txt")
            open(stray, "w").close()
            self.assertFalse(area2.cleanup())
            self.assertTrue(os.path.exists(stray))

    # {"責務":{"test_cleanup_on_exception":"with の中で例外が出ても掃除される"}}
    def test_cleanup_on_exception(self):
        with tempfile.TemporaryDirectory() as tmp:
            area, _ = spill.open_spill({"spill_dir": tmp, "spill_limit_bytes": 100})
            with self.assertRaises(RuntimeError):
                with area:
                    raise RuntimeError("x")
            self.assertEqual(os.listdir(tmp), [])

    # {"責務":{"test_cleanup_without_marker_does_nothing":"目印が無いフォルダは消さない"}}
    def test_cleanup_without_marker_does_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            area, _ = spill.open_spill({"spill_dir": tmp, "spill_limit_bytes": 100})
            os.remove(os.path.join(area.root, spill.MARKER))
            self.assertFalse(area.cleanup())
            self.assertTrue(os.path.isdir(area.root))

    # {"責務":{"test_spill_check_need_vs_limit":"必要量が上限を超えると失敗し、収まれば有効で返る。入る設定は必要量 0"}}
    def test_spill_check_need_vs_limit(self):
        cfg = dict(trainer.DEFAULTS, d_model=512, n_layer=8)
        hw = {"ram_bytes": 64 * 2**20, "cores": 2, "vram_bytes": 0}
        need = spill.overflow_bytes(cfg, hw)
        self.assertGreater(need, 0)
        with tempfile.TemporaryDirectory() as tmp:
            ok = spill.spill_check(dict(cfg, spill_dir=tmp, spill_limit_bytes=need + 1), hw)
            self.assertTrue(ok["enabled"])
            self.assertEqual(ok["need_bytes"], need)
            self.assertEqual(os.listdir(tmp), [])
            with self.assertRaises(spill.SpillError):
                spill.spill_check(dict(cfg, spill_dir=tmp, spill_limit_bytes=need - 1), hw)
            off = spill.spill_check(dict(cfg, spill_dir=tmp), hw)
            self.assertFalse(off["enabled"])
            self.assertTrue(off["warnings"])
        small = spill.overflow_bytes(trainer.DEFAULTS, {"ram_bytes": 8 * GB, "vram_bytes": 0})
        self.assertEqual(small, 0)

    # {"責務":{"test_op_rejects_empty_and_runs":"op は spill_dir が無い要求を拒否し、正しい要求で結果を返す"}}
    def test_op_rejects_empty_and_runs(self):
        self.assertIn("spill_check", trainer.OPS)
        with self.assertRaises(trainer.InputError):
            trainer.OPS["spill_check"]({})
        with self.assertRaises(trainer.InputError):
            trainer.OPS["spill_check"]({"spill_dir": ""})
        with tempfile.TemporaryDirectory() as tmp:
            r = trainer.OPS["spill_check"]({"spill_dir": tmp, "spill_limit_bytes": 1 << 20})
            self.assertTrue(r["enabled"])
            with self.assertRaises(trainer.InputError):
                trainer.OPS["spill_check"]({"spill_dir": tmp, "spill_limit_bytes": -5})


if __name__ == "__main__":
    unittest.main()
