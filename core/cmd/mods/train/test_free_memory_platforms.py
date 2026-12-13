# Windows・Apple の空きメモリ（U905）の試験。
# Windows の API・sysctl・rocm-smi・/proc/meminfo・torch は差し替えて行い、実機の OS 呼出しは試験で行わない。
# {"責務":{"module":"Windows の空き・Apple の空きが取れた時に ram_bytes へ入ること、取れない時は総量へ戻ること、Linux の従来の結果が変わらないこと"},
#  "処理":["_windows_memory を偽の総量と空きで差し替える","_run_cmd を sysctl と rocm-smi の出力で差し替える（呼出し回数も数える）","_read_ram を固定値にし、torch を import 不可にする","detect_platform_resources と hardware.detect の結果を確かめる"],
#  "副作用":{"ファイル":"なし（読取りは差し替える）"}}
import sys
import unittest
from unittest import mock

import hardware
import user_profile as prof

GB = 2**30
LINUX_RAM = 8 * GB  # 差し替えた /proc/meminfo の値（Linux の従来の経路）
PAGE = 16384  # 差し替えた hw.pagesize（Apple Silicon の既定）


# {"責務":{"fake_memory":"_windows_memory の代わり。総量と空きを返し、呼出し回数を数える差し替えを作る"},
#  "引数":{"total":"返す総量（バイト）","avail":"返す空き（バイト）。0 なら取れなかった扱い","ok":"成否（False なら (None, None)）"},
#  "戻り値":{"fake":"call 引数を受けて (total, avail) を返す関数（呼出し回数は fake.calls）"}}
def fake_memory(total, avail, ok=True):
    def fake(call=None):
        fake.calls += 1
        if not ok:
            return None, None
        return total, avail
    fake.calls = 0
    return fake


# {"責務":{"fake_run":"_run_cmd の代わり。コマンドの先頭語と引数で決めた出力を返し、呼出しを記録する差し替えを作る"},
#  "引数":{"table":"キー（sysctl の引数の並びの末尾語、または rocm-smi）から出力（文字列）への辞書"},
#  "戻り値":{"run":"引数の並びを受けて出力を返す関数（記録は run.log に残す）"}}
def fake_run(table):
    def run(args):
        run.log.append(list(args))
        if args[0] == "sysctl":
            return table.get(args[-1])
        return table.get(args[0])
    run.log = []
    return run


# {"責務":{"FreeMemoryPlatformsTest":"Windows・Apple の空きメモリの取得と、取れない時の総量への後退、Linux の不変を確かめる"}}
class FreeMemoryPlatformsTest(unittest.TestCase):
    # {"責務":{"_detect_with":"OS 別の資源と /proc/meminfo と torch を差し替えて hardware.detect を呼ぶ"},
    #  "処理":["torch を None にして NVIDIA の経路を外す","_read_ram を LINUX_RAM にする","platform.system を system にする","_windows_memory を mem にする（None なら呼ばれても取れない扱い）","_run_cmd を run にする（None なら何も返さない）","detect を呼んで結果を返す"],
    #  "引数":{"system":"OS の名前","mem":"_windows_memory の差し替え（fake_memory の戻り値）","run":"_run_cmd の差し替え（fake_run の戻り値）"},
    #  "戻り値":{"hw":"detect の結果の辞書"}}
    def _detect_with(self, system, mem=None, run=None):
        if run is None:
            run = fake_run({})
        if mem is None:
            mem = fake_memory(None, None, ok=False)
        with mock.patch.dict(sys.modules, {"torch": None}), \
                mock.patch.object(hardware, "_read_ram", return_value=LINUX_RAM), \
                mock.patch.object(prof.platform, "system", return_value=system), \
                mock.patch.object(prof, "_windows_memory", side_effect=mem), \
                mock.patch.object(prof, "_run_cmd", side_effect=run):
            return hardware.detect(storage_path="")

    # {"責務":{"test_windows_free_is_used":"Windows の空きが取れた時は、ram_bytes に総量ではなく空きを入れる"}}
    def test_windows_free_is_used(self):
        hw = self._detect_with("Windows", mem=fake_memory(16 * GB, 6 * GB))
        self.assertEqual(hw["ram_bytes"], 6 * GB)  # 空き（総量ではない）

    # {"責務":{"test_windows_memory_read_once":"Windows の総量と空きは GlobalMemoryStatusEx の 1 回の呼出しで取る"}}
    def test_windows_memory_read_once(self):
        mem = fake_memory(16 * GB, 6 * GB)
        self._detect_with("Windows", mem=mem)
        self.assertEqual(mem.calls, 1)

    # {"責務":{"test_windows_unreadable_free_falls_back_to_total":"Windows の空きが 0 で取れない時は、総量のまま（既定への後退）"}}
    def test_windows_unreadable_free_falls_back_to_total(self):
        hw = self._detect_with("Windows", mem=fake_memory(16 * GB, 0))
        self.assertEqual(hw["ram_bytes"], 16 * GB)

    # {"責務":{"test_windows_api_failure_falls_back_to_linux_path":"Windows の API が失敗した時は、RAM の総量も空きも無いものとして /proc/meminfo の値に戻る"}}
    def test_windows_api_failure_falls_back_to_linux_path(self):
        hw = self._detect_with("Windows", mem=fake_memory(None, None, ok=False))
        self.assertEqual(hw["ram_bytes"], LINUX_RAM)

    # {"責務":{"test_windows_free_not_above_total":"空きが総量より大きく読めても、ram_bytes は総量を上限にする"}}
    def test_windows_free_not_above_total(self):
        hw = self._detect_with("Windows", mem=fake_memory(8 * GB, 9 * GB))
        self.assertEqual(hw["ram_bytes"], 8 * GB)

    # {"責務":{"test_apple_free_is_pages_times_pagesize":"Apple の空きは vm.page_free_count × hw.pagesize を入れる"}}
    def test_apple_free_is_pages_times_pagesize(self):
        run = fake_run({"vm.page_free_count": "100000", "hw.memsize": str(16 * GB), "hw.pagesize": str(PAGE)})
        hw = self._detect_with("Darwin", run=run)
        self.assertEqual(hw["ram_bytes"], 100000 * PAGE)

    # {"責務":{"test_apple_free_unreadable_falls_back_to_total":"Apple の空きが読めない時は、sysctl の RAM 総量のまま"}}
    def test_apple_free_unreadable_falls_back_to_total(self):
        run = fake_run({"hw.memsize": str(16 * GB), "hw.pagesize": str(PAGE)})  # vm.page_free_count が無い
        hw = self._detect_with("Darwin", run=run)
        self.assertEqual(hw["ram_bytes"], 16 * GB)

    # {"責務":{"test_apple_free_bad_values_are_none":"Apple の空きの出力が 0・負・文字の時は None を返す"}}
    def test_apple_free_bad_values_are_none(self):
        self.assertIsNone(prof.read_apple_ram_free(fake_run({"vm.page_free_count": "0", "hw.pagesize": str(PAGE)})))
        self.assertIsNone(prof.read_apple_ram_free(fake_run({"vm.page_free_count": "abc", "hw.pagesize": str(PAGE)})))
        self.assertIsNone(prof.read_apple_ram_free(fake_run({"vm.page_free_count": "5"})))  # ページサイズが無い
        self.assertEqual(prof.read_apple_ram_free(fake_run({"vm.page_free_count": "5", "hw.pagesize": "4096"})), 20480)

    # {"責務":{"test_detect_platform_without_extra_is_unchanged":"extra_out を渡さない既存の呼出しは、戻り値の形も sysctl の呼出しも従来どおり"}}
    def test_detect_platform_without_extra_is_unchanged(self):
        run = fake_run({"hw.memsize": str(16 * GB)})
        r = prof.detect_platform_resources("Darwin", run=run, call=None)
        self.assertEqual(r, {"ram_total_bytes": 16 * GB, "amd_vram_used_bytes": None})
        self.assertEqual([a for a in run.log if a[0] == "sysctl"], [["sysctl", "-n", "hw.memsize"]])  # 空きは読まない

    # {"責務":{"test_detect_platform_extra_out_has_free":"extra_out を渡すと ram_free_bytes（空き）が入る。取れない時は None"}}
    def test_detect_platform_extra_out_has_free(self):
        e = {}
        with mock.patch.object(prof, "_windows_memory", return_value=(16 * GB, 5 * GB)):
            prof.detect_platform_resources("Windows", run=fake_run({}), extra_out=e)
        self.assertEqual(e["ram_free_bytes"], 5 * GB)
        e2 = {}
        with mock.patch.object(prof, "_windows_memory", return_value=(None, None)):
            prof.detect_platform_resources("Windows", run=fake_run({}), extra_out=e2)
        self.assertIsNone(e2["ram_free_bytes"])

    # {"責務":{"test_linux_result_unchanged":"Linux は空きを読まず、従来どおり /proc/meminfo の MemAvailable を使う"}}
    def test_linux_result_unchanged(self):
        meminfo = "MemTotal:       16000000 kB\nMemAvailable:    8000000 kB\n"
        run = fake_run({})
        e = {}
        r = prof.detect_platform_resources("Linux", run=run, extra_out=e)
        self.assertIsNone(r["ram_total_bytes"])
        self.assertIsNone(e["ram_free_bytes"])
        self.assertEqual([a[0] for a in run.log], ["rocm-smi"])  # AMD の確認だけ
        with mock.patch("builtins.open", mock.mock_open(read_data=meminfo)):
            with mock.patch.dict(sys.modules, {"torch": None}), \
                    mock.patch.object(prof.platform, "system", return_value="Linux"), \
                    mock.patch.object(prof, "_run_cmd", side_effect=fake_run({})):
                got = hardware.detect(storage_path="")
        self.assertEqual(set(got), {"ram_bytes", "cores", "vram_bytes", "storage_free_bytes"})
        self.assertEqual(got["ram_bytes"], 8000000 * 1024)  # MemAvailable（従来どおり）


if __name__ == "__main__":
    unittest.main()
