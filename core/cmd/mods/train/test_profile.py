# 類型の既定の選択（profile.py・U422）の試験。機器の値は引数で固定し、実機の値に依らない。
# {"責務":{"module":"select_type・defaults_for・apply_overrides・profile_defaults と trainer の profile_defaults op"}}
import unittest

import user_profile as prof
import trainer

GB = 2**30


def hw(vram=0, ram=16, cores=8):
    # {"責務":{"hw":"detect の形の機器情報を GB 単位の引数から作る試験用の補助"},"引数":{"vram":"VRAM（GB）","ram":"RAM（GB）","cores":"コア数"},"戻り値":{"hw":"辞書"}}
    return {"vram_bytes": vram * GB, "ram_bytes": ram * GB, "cores": cores}


class ProfileTest(unittest.TestCase):
    # {"責務":{"test_select_by_resources":"資源の規則で A・B・C・I を選ぶ。境界の値も確かめる"}}
    def test_select_by_resources(self):
        sel = prof.select_type
        self.assertEqual(sel(hw(vram=12), 0)["type"], "A")
        self.assertEqual(sel(hw(vram=11.9, ram=16), 0)["type"], "B")
        self.assertEqual(sel(hw(ram=2), 100 * GB)["type"], "C")
        self.assertEqual(sel(hw(ram=2), 10 * GB)["type"], "B")
        self.assertEqual(sel(hw(ram=4), 100 * GB)["type"], "B")  # 4 GB ちょうどは C にしない
        self.assertEqual(sel(hw(ram=2), None)["type"], "B")
        self.assertEqual(sel(hw(vram=24), 0, oversize=True)["type"], "I")
        self.assertEqual(sel({"vram_bytes": 0, "ram_bytes": None, "cores": None}, None)["type"], "B")

    # {"責務":{"test_intent_overlay":"意図で D〜H を重ねる。C と I は重ねず、資源の類型を残す"}}
    def test_intent_overlay(self):
        r = prof.select_type(hw(vram=16), 0, "G")
        self.assertEqual((r["type"], r["resource_type"]), ("G", "A"))
        self.assertEqual(prof.select_type(hw(ram=2), 100 * GB, "E")["type"], "C")
        self.assertEqual(prof.select_type(hw(), 0, "D", oversize=True)["type"], "I")
        with self.assertRaises(prof.ProfileError):
            prof.select_type(hw(), 0, "Z")
        with self.assertRaises(prof.ProfileError):
            prof.select_type(hw(), 0, "A")  # 資源の類型は意図として選べない

    # {"責務":{"test_defaults_values":"割合から threads と ram_limit_mb を設計書の式で出す。取れない値は 0"}}
    def test_defaults_values(self):
        d = prof.defaults_for("A", hw(vram=16, ram=16, cores=8))
        self.assertEqual((d["threads"], d["nice"], d["pause"]), (6, 0, True))
        self.assertEqual(d["ram_limit_mb"], int(16 * GB * 0.7 / 2**20))
        self.assertEqual(prof.defaults_for("E", hw(cores=2))["threads"], 1)  # 0.5 の切り捨ては 0 だが最小 1
        self.assertEqual(prof.defaults_for("G", hw())["nice"], 19)
        self.assertFalse(prof.defaults_for("F", hw())["pause"])
        z = prof.defaults_for("B", {"cores": None, "ram_bytes": None, "vram_bytes": 0})
        self.assertEqual((z["threads"], z["ram_limit_mb"]), (0, 0))
        self.assertEqual(set(prof.TABLE), set("ABCDEFGHI"))

    # {"責務":{"test_overrides_apply_and_warn":"上書きが効き、危ない値には警告が付く。範囲内の安全な値は警告なし"}}
    def test_overrides_apply_and_warn(self):
        base = prof.defaults_for("D", hw())
        out, w = prof.apply_overrides(base, {"threads": 2, "nice": 15, "ram_limit_mb": 1000, "pause": True}, "D", hw())
        self.assertEqual((out["threads"], out["nice"], out["ram_limit_mb"]), (2, 15, 1000))
        self.assertEqual(w, [])
        _, w = prof.apply_overrides(base, {"threads": 8}, "D", hw())
        self.assertEqual(len(w), 1)
        _, w = prof.apply_overrides(base, {"threads": 99}, "D", hw())
        self.assertEqual(len(w), 1)
        _, w = prof.apply_overrides(base, {"nice": 0}, "D", hw())
        self.assertIn("nice", w[0])
        _, w = prof.apply_overrides(prof.defaults_for("A", hw()), {"nice": 0}, "A", hw())
        self.assertEqual(w, [])
        _, w = prof.apply_overrides(base, {"ram_limit_mb": 0}, "D", hw())
        self.assertEqual(len(w), 1)
        _, w = prof.apply_overrides(base, {"ram_limit_mb": int(16 * 1024 * 0.95)}, "D", hw())
        self.assertIn("90%", w[0])
        _, w = prof.apply_overrides(base, {"pause": False}, "D", hw())
        self.assertIn("pause", w[0])
        _, w = prof.apply_overrides(base, {"pause": False}, "E", hw())
        self.assertEqual(w, [])

    # {"責務":{"test_overrides_reject_out_of_range":"型・範囲・未知のキーを拒否する（警告ではなく失敗）"}}
    def test_overrides_reject_out_of_range(self):
        base = prof.defaults_for("B", hw())
        bads = [{"threads": -1}, {"threads": 1.5}, {"threads": True}, {"nice": 20}, {"nice": -1}, {"nice": "5"},
                {"ram_limit_mb": -1}, {"ram_limit_mb": 1.0}, {"pause": 1}, {"pause": "true"}, {"bogus": 1}]
        for bad in bads:
            with self.assertRaises(prof.ProfileError, msg=str(bad)):
                prof.apply_overrides(base, bad, "B", hw())
        with self.assertRaises(prof.ProfileError):
            prof.apply_overrides(base, [1], "B", hw())
        self.assertEqual(prof.apply_overrides(base, None, "B", hw())[1], [])

    # {"責務":{"test_profile_defaults_shape":"結果の形と、C・I で退避の案内が付くこと"}}
    def test_profile_defaults_shape(self):
        r = prof.profile_defaults({"intent": "none"}, hw(vram=16), 0)
        self.assertEqual(r["type"], "A")
        self.assertEqual(r["defaults"], r["effective"])
        self.assertEqual(r["warnings"], [])
        c = prof.profile_defaults({"intent": "none"}, hw(ram=2), 100 * GB)
        self.assertEqual(c["type"], "C")
        self.assertTrue(any("spill_check" in x for x in c["warnings"]))
        o = prof.profile_defaults({"intent": "H", "oversize": True, "overrides": {"nice": 3}}, hw(), 0)
        self.assertEqual((o["type"], o["effective"]["nice"]), ("I", 3))

    # {"責務":{"test_profile_defaults_rejects_bad_input":"intent・oversize の型の誤りを拒否する"}}
    def test_profile_defaults_rejects_bad_input(self):
        for bad in ({}, {"intent": 3}, {"intent": "none", "oversize": "yes"}, {"intent": "none", "overrides": 5}):
            with self.assertRaises(prof.ProfileError, msg=str(bad)):
                prof.profile_defaults(bad, hw(), 0)

    # {"責務":{"test_op_rejects_empty_and_runs":"op は空の要求と不正な上書きを拒否し、実機の detect で結果を返す"}}
    def test_op_rejects_empty_and_runs(self):
        self.assertIn("profile_defaults", trainer.OPS)
        for bad in ({}, {"intent": "none", "overrides": {"nice": 99}}):
            with self.assertRaises(trainer.InputError, msg=str(bad)):
                trainer.OPS["profile_defaults"](bad)
        r = trainer.OPS["profile_defaults"]({"intent": "none", "storage_path": "."})
        self.assertIn(r["type"], set("ABCI"))
        self.assertEqual(set(r["hardware"]), {"ram_bytes", "cores", "vram_bytes", "storage_free_bytes"})


if __name__ == "__main__":
    unittest.main()
