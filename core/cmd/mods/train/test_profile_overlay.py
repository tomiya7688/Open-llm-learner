# 利用者が選ぶ型（L 推論のみ・M 夜と昼・N 不安定回線）の重ねる規則（U464）の試験。機器の値は引数で固定する。
# {"責務":{"module":"combine_strict・overlay_types・profile_defaults の重ねる型の扱いを確かめる"},
#  "処理":["厳しい側の合成の規則を確かめる","L・M・N の重ね方と型の名前の並びを確かめる","入力の誤りと、profile_defaults への接続を確かめる"],
#  "引数":[],"戻り値":[],"副作用":"なし"}
import unittest

import user_profile as prof

GB = 2**30


def hw(vram=0, ram=16, cores=8):
    # {"責務":{"hw":"detect の形の機器情報を GB 単位の引数から作る試験用の補助"},"引数":{"vram":"VRAM（GB）","ram":"RAM（GB）","cores":"コア数"},"戻り値":{"hw":"辞書"}}
    return {"vram_bytes": vram * GB, "ram_bytes": ram * GB, "cores": cores}


class ProfileOverlayTest(unittest.TestCase):
    # {"責務":{"test_combine_strict_rules":"厳しい側の規則（threads・RAM は小さい方、nice は大きい方、pause は一つでも有効なら有効）と 0 の扱い"}}
    def test_combine_strict_rules(self):
        a = {"threads": 6, "nice": 0, "ram_limit_mb": 1000, "pause": False}
        b = {"threads": 2, "nice": 5, "ram_limit_mb": 500, "pause": True}
        self.assertEqual(prof.combine_strict([a, b]),
                         {"threads": 2, "nice": 5, "ram_limit_mb": 500, "pause": True})
        # 0 は取れない・無制限なので、厳しい側の判定に使わない
        z = {"threads": 0, "nice": 0, "ram_limit_mb": 0, "pause": False}
        self.assertEqual(prof.combine_strict([z, b])["threads"], 2)
        self.assertEqual(prof.combine_strict([z, b])["ram_limit_mb"], 500)
        self.assertEqual(prof.combine_strict([z, z])["threads"], 0)
        self.assertEqual(prof.combine_strict([a])["nice"], 0)
        self.assertEqual(prof.combine_strict([a]), a)
        with self.assertRaises(ValueError):
            prof.combine_strict([])

    # {"責務":{"test_overlay_none_keeps_base":"型が無ければ基の値と類型をそのまま返す"}}
    def test_overlay_none_keeps_base(self):
        base = prof.defaults_for("B", hw())
        values, name, notes = prof.overlay_types(base, "B", [], hw())
        self.assertEqual((values, name, notes), (base, "B", []))
        self.assertIsNot(values, base)  # 基の辞書は書き換えない（コピーを返す）

    # {"責務":{"test_L_replaces_training_values":"L は推論の値（0.25・nice 5・RAM 0.3・pause 無効）に置き換え、基の学習の値を使わない"}}
    def test_L_replaces_training_values(self):
        base = prof.defaults_for("A", hw(vram=16))
        values, name, notes = prof.overlay_types(base, "A", ["L"], hw(vram=16))
        self.assertEqual(name, "L")
        self.assertEqual(values, {"threads": 2, "nice": 5, "ram_limit_mb": int(16 * GB * 0.3 / 2**20),
                                  "pause": False})
        self.assertTrue(any("学習の設定は使いません" in n for n in notes))

    # {"責務":{"test_L_with_M_day_and_N_names":"L と M は昼の値だけを使い、N は値を変えず、型の名前は L・M・N の順で並ぶ"}}
    def test_L_with_M_and_N_names_and_values(self):
        base = prof.defaults_for("A", hw(vram=16))
        values, name, _ = prof.overlay_types(base, "A", ["N", "M", "L"], hw(vram=16))
        self.assertEqual(name, "LMN")
        # M の夜の値（pause 必須・nice 0）は使わないので、pause は無効のまま
        self.assertFalse(values["pause"])
        self.assertEqual(values["nice"], 5)
        values2, name2, _ = prof.overlay_types(base, "A", ["L"], hw(vram=16))
        self.assertEqual(values, values2)

    # {"責務":{"test_M_strict_of_night_and_day":"M は夜（H）と昼（F）を厳しい側で一つに合成する。基の値も一緒に比べる"}}
    def test_M_strict_of_night_and_day(self):
        base = prof.defaults_for("B", hw())  # B: threads 4・nice 5・RAM 0.6・pause 有効
        values, name, notes = prof.overlay_types(base, "B", ["M"], hw())
        self.assertEqual(name, "BM")
        # threads: 基 4・夜 6・昼 2 の最小は 2 / nice: 基 5・夜 0・昼 5 の最大は 5
        # RAM: 基 0.6・夜 0.7・昼 0.3 の最小は 0.3 / pause: 夜が有効なので有効
        self.assertEqual(values, {"threads": 2, "nice": 5, "ram_limit_mb": int(16 * GB * 0.3 / 2**20),
                                  "pause": True})
        self.assertTrue(any("夜と昼" in n for n in notes))

    # {"責務":{"test_N_changes_no_values":"N は値を変えず、型の名前だけに並ぶ"}}
    def test_N_changes_no_values(self):
        base = prof.defaults_for("D", hw())
        values, name, notes = prof.overlay_types(base, "D", ["N"], hw())
        self.assertEqual((values, name), (base, "DN"))
        self.assertTrue(any("既定の値を変えません" in n for n in notes))

    # {"責務":{"test_type_name_order_is_fixed":"重ねた型の並びは入力の順に依らず、基の類型の後ろに L・M・N の順で付く"}}
    def test_type_name_order_is_fixed(self):
        base = prof.defaults_for("A", hw(vram=16))
        _, n1, _ = prof.overlay_types(base, "A", ["N", "M"], hw(vram=16))
        _, n2, _ = prof.overlay_types(base, "A", ["M", "N"], hw(vram=16))
        self.assertEqual(n1, "AMN")
        self.assertEqual(n1, n2)
        _, n3, _ = prof.overlay_types(base, "C", ["N"], hw())
        self.assertEqual(n3, "CN")  # 資源の類型 C が残る

    # {"責務":{"test_overlay_rejects_bad_types":"型の一覧の形・未知の型・重複を拒否する"}}
    def test_overlay_rejects_bad_types(self):
        base = prof.defaults_for("B", hw())
        for bad in (["J"], ["M", "M"], "M", [1], [None], ["l"]):
            with self.assertRaises(prof.ProfileError, msg=str(bad)):
                prof.overlay_types(base, "B", bad, hw())

    # {"責務":{"test_profile_defaults_with_overlay":"profile_defaults が型の名前を返し、上書きを重ねた後の値に効く"}}
    def test_profile_defaults_with_overlay(self):
        r = prof.profile_defaults({"intent": "none", "profile_types": ["M"]}, hw(vram=16), 0)
        self.assertEqual(r["type"], "AM")
        self.assertIn("重ねた型 AM", r["reason"])
        self.assertNotEqual(r["defaults"], prof.defaults_for("A", hw(vram=16)))
        o = prof.profile_defaults({"intent": "none", "profile_types": ["L"], "overrides": {"threads": 1}},
                                  hw(vram=16), 0)
        self.assertEqual((o["type"], o["effective"]["threads"]), ("L", 1))
        self.assertEqual(o["defaults"]["threads"], 2)

    # {"責務":{"test_profile_defaults_overlay_with_intent":"推論のみ L と学習の意図は同時に指定できず、M は意図と重なる"}}
    def test_profile_defaults_overlay_with_intent(self):
        with self.assertRaises(prof.ProfileError):
            prof.profile_defaults({"intent": "D", "profile_types": ["L"]}, hw(), 0)
        m = prof.profile_defaults({"intent": "D", "profile_types": ["M"]}, hw(), 0)
        self.assertEqual(m["type"], "DM")
        self.assertTrue(m["effective"]["pause"])

    # {"責務":{"test_profile_defaults_C_warning_rules":"C に L を重ねると退避の案内は出ず、C に N を重ねると案内が残る"}}
    def test_profile_defaults_C_warning_rules(self):
        c_n = prof.profile_defaults({"intent": "none", "profile_types": ["N"]}, hw(ram=2), 100 * GB)
        self.assertEqual(c_n["type"], "CN")
        self.assertTrue(any("spill_check" in x for x in c_n["warnings"]))
        c_l = prof.profile_defaults({"intent": "none", "profile_types": ["L"]}, hw(ram=2), 100 * GB)
        self.assertFalse(any("spill_check" in x for x in c_l["warnings"]))

    # {"責務":{"test_profile_defaults_rejects_bad_overlay_input":"profile_types の形の誤りを profile_defaults が拒否する"}}
    def test_profile_defaults_rejects_bad_overlay_input(self):
        for bad in ({"intent": "none", "profile_types": "L"}, {"intent": "none", "profile_types": ["J"]}):
            with self.assertRaises(prof.ProfileError, msg=str(bad)):
                prof.profile_defaults(bad, hw(), 0)


if __name__ == "__main__":
    unittest.main()
