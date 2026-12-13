# 類型の既定の CPU（スレッド数の割合）と資源の設定の既定の接続（U948・候補 M1）の試験。機器の値は引数で固定し、実機の値に依らない。
# {"責務":{"module":"user_profile の一般の人の類型（B・C・F）の割合と、resource_modes.defaults_from_profile の接続を確かめる"}}
import unittest

import resource_modes as rm
import user_profile as prof

GB = 2**30


def hw(cores=8):
    # {"責務":{"hw":"detect の形の機器情報を、コア数の引数から作る試験用の補助（RAM と VRAM は十分な値で固定）"},"引数":{"cores":"論理コア数"},"戻り値":{"hw":"辞書"}}
    return {"vram_bytes": 0, "ram_bytes": 16 * GB, "cores": cores}


class DefaultConnectionTest(unittest.TestCase):
    # {"責務":{"test_general_types_ratio_in_design_range":"一般の人の類型 B・C・F の既定の割合が、設計書の 0.25 以上 0.5 以下に入る"}}
    def test_general_types_ratio_in_design_range(self):
        for t in ("B", "C", "F"):
            ratio = prof.TABLE[t][0]
            self.assertGreaterEqual(ratio, 0.25, t)
            self.assertLessEqual(ratio, 0.5, t)

    # {"責務":{"test_profile_threads_follow_cores":"既定で使う threads は、論理コア数に類型の割合を掛けて切り捨てた値になる"}}
    def test_profile_threads_follow_cores(self):
        self.assertEqual(prof.defaults_for("B", hw(cores=8))["threads"], 4)
        self.assertEqual(prof.defaults_for("C", hw(cores=16))["threads"], 8)
        self.assertEqual(prof.defaults_for("F", hw(cores=8))["threads"], 2)
        self.assertEqual(prof.defaults_for("F", hw(cores=2))["threads"], 1)  # 切り捨ては 0 だが最小 1

    # {"責務":{"test_resource_defaults_use_profile_threads":"類型の既定の threads が、資源の設定の待機と応答の既定に入り、コア数で決まる"}}
    def test_resource_defaults_use_profile_threads(self):
        m = rm.defaults_from_profile("B", hw(cores=8))
        self.assertEqual((m["idle_threads"], m["busy_threads"]), (4, 4))
        self.assertEqual(rm.defaults_from_profile("C", hw(cores=16))["busy_threads"], 8)
        self.assertEqual(rm.defaults_from_profile("F", hw(cores=2))["idle_threads"], 1)

    # {"責務":{"test_resource_defaults_fallback_without_cores":"コア数が取れない時は DEFAULTS の threads を残す"}}
    def test_resource_defaults_fallback_without_cores(self):
        m = rm.defaults_from_profile("B", hw(cores=None))
        self.assertEqual(m["idle_threads"], rm.DEFAULTS["idle_threads"])
        self.assertEqual(m["busy_threads"], rm.DEFAULTS["busy_threads"])

    # {"責務":{"test_resource_defaults_are_valid_and_unchanged_nice":"接続した既定は検査を通り、threads 以外の既定（nice など）は変えない。DEFAULTS 自体も変えない"}}
    def test_resource_defaults_are_valid_and_unchanged_nice(self):
        m = rm.defaults_from_profile("B", hw(cores=8))
        checked = rm.validate_modes(m)
        self.assertEqual(checked["idle_nice"], rm.DEFAULTS["idle_nice"])
        self.assertEqual(checked["busy_nice"], rm.DEFAULTS["busy_nice"])
        self.assertEqual(rm.DEFAULTS["busy_threads"], 0)
        self.assertEqual(rm.DEFAULTS["idle_threads"], 1)


if __name__ == "__main__":
    unittest.main()
