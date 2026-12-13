# hardware.detect への AMD・Apple・Windows の資源の接続（U902）の試験。
# OS の呼出し（detect_platform_resources・rocm-smi の総量・RAM の読取り・torch）は差し替え（モック）で行い、実機が無くても確かめられる。
# {"責務":{"module":"Linux の結果の形が変わらないこと、AMD の VRAM・Apple と Windows の RAM が入ること、検出が失敗した時に既定へ戻ること"},
#  "処理":["detect_platform_resources を偽の辞書で差し替える","AMD の総量の読取りを偽の値で差し替える","torch を import 不可にして NVIDIA の経路を外す","_read_ram を固定値にして既定の経路を確かめる"],
#  "副作用":{"ファイル":"なし（読取りは差し替える）"}}
import sys
import unittest
from unittest import mock

import hardware
import user_profile as prof

GB = 2**30
LINUX_RAM = 8 * GB  # 差し替えた /proc/meminfo の値（Linux の従来の経路）


# {"責務":{"HardwarePlatformsTest":"detect が OS 別の資源を既定の値へ接続することを、外部の読取りを差し替えて確かめる"}}
class HardwarePlatformsTest(unittest.TestCase):
    # {"責務":{"_detect_with":"detect_platform_resources・AMD の総量・_read_ram・torch を差し替えて hardware.detect を呼ぶ"},
    #  "処理":["torch を None にして import を失敗させる（NVIDIA の経路を外す）","_read_ram を固定値にする","detect_platform_resources を platform の戻り値（または例外）にする","AMD の総量を total の値（または例外）にする","detect を呼んで結果を返す"],
    #  "引数":{"platform":"detect_platform_resources の戻り値（例外の時は Exception の実体）","total":"read_amd_vram_total の戻り値（例外の時は Exception の実体）"},
    #  "戻り値":{"hw":"detect の結果の辞書"}}
    def _detect_with(self, platform, total=None):
        def plat_side(*a, **k):
            if isinstance(platform, Exception):
                raise platform
            return platform

        def total_side(*a, **k):
            if isinstance(total, Exception):
                raise total
            return total

        with mock.patch.dict(sys.modules, {"torch": None}), \
                mock.patch.object(hardware, "_read_ram", return_value=LINUX_RAM), \
                mock.patch.object(prof, "detect_platform_resources", side_effect=plat_side), \
                mock.patch.object(prof, "read_amd_vram_total", side_effect=total_side):
            return hardware.detect()

    # {"責務":{"test_linux_result_unchanged":"Linux（OS 別の資源が無い）の detect は従来どおりの形と値を返す"}}
    def test_linux_result_unchanged(self):
        hw = self._detect_with({"ram_total_bytes": None, "amd_vram_used_bytes": None})
        self.assertEqual(set(hw), {"ram_bytes", "cores", "vram_bytes", "storage_free_bytes"})
        self.assertEqual(hw["ram_bytes"], LINUX_RAM)  # 従来の /proc/meminfo の値
        self.assertEqual(hw["vram_bytes"], 0)  # GPU が無い時の従来の既定
        self.assertIsNone(hw["storage_free_bytes"])  # 場所を指定しない時は未測定
        self.assertIsInstance(hw["cores"], int)

    # {"責務":{"test_amd_vram_free_is_total_minus_used":"AMD の総量と使用量から空き VRAM を求め、vram_bytes に入れる"}}
    def test_amd_vram_free_is_total_minus_used(self):
        hw = self._detect_with({"ram_total_bytes": None, "amd_vram_used_bytes": 1 * GB}, total=12 * GB)
        self.assertEqual(hw["vram_bytes"], 11 * GB)
        self.assertEqual(hw["ram_bytes"], LINUX_RAM)  # RAM は従来どおり

    # {"責務":{"test_apple_ram_total_is_used":"Apple の RAM 総量が取れた時は ram_bytes に入る"}}
    def test_apple_ram_total_is_used(self):
        hw = self._detect_with({"ram_total_bytes": 16 * GB, "amd_vram_used_bytes": None})
        self.assertEqual(hw["ram_bytes"], 16 * GB)
        self.assertEqual(hw["vram_bytes"], 0)

    # {"責務":{"test_windows_ram_total_is_used":"Windows の RAM 総量が取れた時は ram_bytes に入る"}}
    def test_windows_ram_total_is_used(self):
        hw = self._detect_with({"ram_total_bytes": 8 * GB, "amd_vram_used_bytes": None})
        self.assertEqual(hw["ram_bytes"], 8 * GB)
        self.assertEqual(set(hw), {"ram_bytes", "cores", "vram_bytes", "storage_free_bytes"})

    # {"責務":{"test_failure_falls_back_to_default":"検出が例外や取れない値になった時は、既定の経路に戻り、例外で止まらない"}}
    def test_failure_falls_back_to_default(self):
        # 検出そのものが失敗した時
        hw = self._detect_with(RuntimeError("boom"))
        self.assertEqual(hw["ram_bytes"], LINUX_RAM)
        self.assertEqual(hw["vram_bytes"], 0)
        # AMD の使用量はあるが総量が取れない時は、空きを出さない
        hw = self._detect_with({"ram_total_bytes": None, "amd_vram_used_bytes": 1 * GB}, total=None)
        self.assertEqual(hw["vram_bytes"], 0)
        # 総量の読取りが例外の時も、0 のまま
        hw = self._detect_with({"ram_total_bytes": None, "amd_vram_used_bytes": 1 * GB}, total=OSError("x"))
        self.assertEqual(hw["vram_bytes"], 0)
        self.assertEqual(hw["ram_bytes"], LINUX_RAM)


if __name__ == "__main__":
    unittest.main()
