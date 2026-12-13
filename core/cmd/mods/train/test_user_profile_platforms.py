# AMD・Apple・Windows の資源の検知（user_profile の detect_platform_resources など）の試験。
# 外部コマンドと Windows の API は差し替え（モック）で行い、実機が無くても確かめられる。
# {"責務":{"module":"Windows の RAM 総量・Apple の RAM 総量・AMD の VRAM 使用量の読取りと、取れない時の None、Linux の検知の不変を確かめる"},
#  "処理":["Windows の API を偽の構造体の値で差し替える","sysctl と rocm-smi の出力を偽の文字列で差し替える","Linux の hardware.detect の結果の形が変わらないことを見る"],
#  "副作用":{"ファイル":"なし（読取りは差し替える）"}}
import unittest
from unittest import mock

import hardware
import user_profile as prof

GB = 2**30
ROCM_OK = ("GPU[0]\t\t: VRAM Total Memory (B): 17163091968\n"
           "GPU[0]\t\t: VRAM Total Used Memory (B): 1073741824\n")
ROCM_TWO = ("GPU[0]\t\t: VRAM Total Used Memory (B): 100\n"
            "GPU[1]\t\t: VRAM Total Used Memory (B): 250\n")


# {"責務":{"fake_fill":"GlobalMemoryStatusEx の代わりに、構造体の ullTotalPhys を入れて成功を返す差し替え"},
#  "引数":{"total":"入れる RAM の総量（バイト）","ok":"返す成否（1 か 0）"},"戻り値":{"call":"構造体を受ける関数"}}
def fake_fill(total, ok=1):
    def call(st):
        st.ullTotalPhys = total
        return ok
    return call


# {"責務":{"fake_run":"外部コマンドの代わりに、コマンドの並びごとに決めた出力を返す差し替えを作る"},
#  "引数":{"table":"コマンドの先頭語（sysctl・rocm-smi）から、出力（文字列）か例外（Exception）への辞書"},
#  "戻り値":{"run":"引数の並びを受けて出力を返す関数。table に無いものは None"}}
def fake_run(table):
    def run(args):
        v = table.get(args[0])
        if isinstance(v, Exception):
            raise v
        return v
    return run


class WindowsRamTest(unittest.TestCase):
    # {"責務":{"test_windows_total":"Windows の RAM の総量を差し替えた API から読める"}}
    def test_windows_total(self):
        self.assertEqual(prof._windows_ram_total(fake_fill(16 * GB)), 16 * GB)

    # {"責務":{"test_windows_failure_is_none":"API が失敗（0）か、総量が 0 なら None"}}
    def test_windows_failure_is_none(self):
        self.assertIsNone(prof._windows_ram_total(fake_fill(16 * GB, ok=0)))
        self.assertIsNone(prof._windows_ram_total(fake_fill(0)))

    # {"責務":{"test_windows_api_error_is_none":"API の呼出しが例外（Windows 以外など）でも None"}}
    def test_windows_api_error_is_none(self):
        def boom(st):
            raise OSError("no api")
        self.assertIsNone(prof._windows_ram_total(boom))


class AppleRamTest(unittest.TestCase):
    # {"責務":{"test_apple_total":"sysctl hw.memsize の出力を整数にして返す"}}
    def test_apple_total(self):
        run = fake_run({"sysctl": "34359738368\n"})
        self.assertEqual(prof.read_apple_ram_total(run), 32 * GB)

    # {"責務":{"test_apple_none_cases":"出力が無い・読めない・0 以下の時は None"}}
    def test_apple_none_cases(self):
        self.assertIsNone(prof.read_apple_ram_total(fake_run({})))  # コマンドが無い（None）
        self.assertIsNone(prof.read_apple_ram_total(fake_run({"sysctl": "abc"})))  # 読めない
        self.assertIsNone(prof.read_apple_ram_total(fake_run({"sysctl": "0"})))  # 0 以下

    # {"責務":{"test_run_cmd_missing_binary":"実行ファイルが無い時は subprocess を呼ばず None"}}
    def test_run_cmd_missing_binary(self):
        with mock.patch("shutil.which", return_value=None), mock.patch("subprocess.run") as sp:
            self.assertIsNone(prof._run_cmd(["sysctl", "-n", "hw.memsize"]))
            sp.assert_not_called()

    # {"責務":{"test_run_cmd_failure":"終了コードが 0 以外・時間切れは None"}}
    def test_run_cmd_failure(self):
        done = mock.Mock(returncode=1, stdout="x")
        with mock.patch("shutil.which", return_value="/usr/sbin/sysctl"), \
                mock.patch("subprocess.run", return_value=done):
            self.assertIsNone(prof._run_cmd(["sysctl"]))
        with mock.patch("shutil.which", return_value="/usr/sbin/sysctl"), \
                mock.patch("subprocess.run", side_effect=prof.subprocess.TimeoutExpired("sysctl", 5)):
            self.assertIsNone(prof._run_cmd(["sysctl"]))


class AmdVramTest(unittest.TestCase):
    # {"責務":{"test_amd_used_single":"rocm-smi の使用量の行を読み、バイトで返す"}}
    def test_amd_used_single(self):
        self.assertEqual(prof.read_amd_vram_used(fake_run({"rocm-smi": ROCM_OK})), 1073741824)

    # {"責務":{"test_amd_used_sums_gpus":"複数の GPU は使用量を合計する"}}
    def test_amd_used_sums_gpus(self):
        self.assertEqual(prof.read_amd_vram_used(fake_run({"rocm-smi": ROCM_TWO})), 350)

    # {"責務":{"test_amd_unreadable_is_none":"コマンドが無い・出力が読めない・空の時は None（GPU が無い扱いにしない）"}}
    def test_amd_unreadable_is_none(self):
        self.assertIsNone(prof.read_amd_vram_used(fake_run({})))  # コマンドが無い
        self.assertIsNone(prof.read_amd_vram_used(fake_run({"rocm-smi": ""})))  # 空
        self.assertIsNone(prof.read_amd_vram_used(fake_run({"rocm-smi": "ERROR: no GPU\n"})))  # 形が違う
        self.assertIsNone(prof.read_amd_vram_used(fake_run({"rocm-smi": "GPU[0] : VRAM Total Used Memory (B): x\n"})))


class DetectPlatformTest(unittest.TestCase):
    # {"責務":{"test_windows_detect":"Windows では RAM 総量を読み、AMD の使用量も読む"}}
    def test_windows_detect(self):
        r = prof.detect_platform_resources("Windows", run=fake_run({"rocm-smi": ROCM_OK}), call=fake_fill(8 * GB))
        self.assertEqual(r, {"ram_total_bytes": 8 * GB, "amd_vram_used_bytes": 1073741824})

    # {"責務":{"test_apple_detect":"Darwin では sysctl の RAM 総量を読む。AMD が無ければ使用量は None"}}
    def test_apple_detect(self):
        r = prof.detect_platform_resources("Darwin", run=fake_run({"sysctl": "17179869184"}), call=fake_fill(1))
        self.assertEqual(r, {"ram_total_bytes": 16 * GB, "amd_vram_used_bytes": None})

    # {"責務":{"test_unknown_os_none":"Windows と Darwin 以外（Linux など）は RAM 総量を None にし、外部も呼ばない"}}
    def test_linux_leaves_ram_none(self):
        run = mock.Mock(return_value=None)
        call = mock.Mock(return_value=1)
        r = prof.detect_platform_resources("Linux", run=run, call=call)
        self.assertIsNone(r["ram_total_bytes"])
        call.assert_not_called()  # Windows の API は呼ばない
        self.assertEqual([c.args[0][0] for c in run.call_args_list], ["rocm-smi"])  # AMD の確認だけ

    # {"責務":{"test_windows_unreadable_is_none":"Windows の API が失敗したら RAM 総量は None"}}
    def test_windows_unreadable_is_none(self):
        r = prof.detect_platform_resources("Windows", run=fake_run({}), call=fake_fill(8 * GB, ok=0))
        self.assertEqual(r, {"ram_total_bytes": None, "amd_vram_used_bytes": None})


class LinuxUnchangedTest(unittest.TestCase):
    # {"責務":{"test_linux_detect_shape":"hardware.detect の結果の形（キー）が変わらず、RAM は /proc/meminfo の値のまま"}}
    def test_linux_detect_shape(self):
        meminfo = "MemTotal:       16000000 kB\nMemAvailable:    8000000 kB\n"
        with mock.patch("builtins.open", mock.mock_open(read_data=meminfo)):
            got = hardware.detect(storage_path="")
        self.assertEqual(set(got), {"ram_bytes", "cores", "vram_bytes", "storage_free_bytes"})
        self.assertEqual(got["ram_bytes"], 8000000 * 1024)  # MemAvailable を使う（従来どおり）
        self.assertIsNone(got["storage_free_bytes"])

    # {"責務":{"test_linux_read_ram_fallback":"MemAvailable が無ければ MemTotal を使う（従来どおり）"}}
    def test_linux_read_ram_fallback(self):
        with mock.patch("builtins.open", mock.mock_open(read_data="MemTotal:  1000 kB\n")):
            self.assertEqual(hardware._read_ram(), 1000 * 1024)


if __name__ == "__main__":
    unittest.main()
