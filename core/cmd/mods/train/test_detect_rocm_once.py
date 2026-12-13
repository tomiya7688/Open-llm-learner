# hardware.detect が rocm-smi を 1 回だけ呼ぶこと（U906）の試験。
# 外部コマンドの実行（user_profile._run_cmd）を数える差し替えに置き換え、実機の rocm-smi は呼ばない。
# {"責務":{"module":"空き VRAM の計算で rocm-smi を 2 回呼ばないこと、結果の形と値が従来どおりであること"},
#  "処理":["_run_cmd を数える偽の関数に差し替える（rocm-smi の出力は固定）","torch を import 不可にして NVIDIA の経路を外す","_read_ram を固定値にする","detect の結果の形と vram_bytes（総量 − 使用量）を確かめる"],
#  "副作用":{"ファイル":"なし（読取りは差し替える）"}}
import sys
import unittest
from unittest import mock

import hardware
import user_profile as prof

GB = 2**30
LINUX_RAM = 8 * GB  # 差し替えた /proc/meminfo の値
ROCM_OK = ("GPU[0]\t\t: VRAM Total Memory (B): 17163091968\n"
           "GPU[0]\t\t: VRAM Total Used Memory (B): 1073741824\n")


# {"責務":{"CountingRun":"_run_cmd の代わり。rocm-smi の呼出し回数を数え、出力を固定の文字列で返す"},
#  "フィールド":{"calls":"rocm-smi を呼んだ回数","out":"rocm-smi の出力（固定）"}}
class CountingRun:
    # {"責務":{"__init__":"呼出し回数を 0 にし、rocm-smi の出力を決める"},
    #  "引数":{"out":"rocm-smi の標準出力（文字列）"}}
    def __init__(self, out):
        self.calls = 0
        self.out = out

    # {"責務":{"__call__":"引数の並びを受け、rocm-smi の呼出しなら回数を増やして出力を返す"},
    #  "引数":{"args":"コマンドと引数の一覧"},"戻り値":{"out":"rocm-smi の出力（他のコマンドは None）"}}
    def __call__(self, args):
        if args and args[0] == "rocm-smi":
            self.calls += 1
            return self.out
        return None


# {"責務":{"DetectRocmOnceTest":"detect が rocm-smi を 1 回だけ呼び、結果の形と値が従来どおりであることを確かめる"}}
class DetectRocmOnceTest(unittest.TestCase):
    # {"責務":{"_detect_counting":"rocm-smi を数える差し替えの下で hardware.detect を呼び、結果と呼出し回数を返す"},
    #  "処理":["torch を None にして NVIDIA の経路を外す","_read_ram を固定値にする","_run_cmd を CountingRun に差し替える","detect を呼ぶ"],
    #  "戻り値":{"hw":"detect の結果の辞書","calls":"rocm-smi の呼出し回数"}}
    def _detect_counting(self):
        run = CountingRun(ROCM_OK)
        with mock.patch.dict(sys.modules, {"torch": None}), \
                mock.patch.object(hardware, "_read_ram", return_value=LINUX_RAM), \
                mock.patch.object(prof, "_run_cmd", side_effect=run):
            hw = hardware.detect(storage_path="")
        return hw, run.calls

    # {"責務":{"test_rocm_smi_called_once":"空き VRAM の計算があっても rocm-smi は 1 回だけ呼ばれる"}}
    def test_rocm_smi_called_once(self):
        _, calls = self._detect_counting()
        self.assertEqual(calls, 1)

    # {"責務":{"test_result_shape_and_value_unchanged":"結果のキーは従来の 4 つ、vram_bytes は総量 − 使用量のまま"}}
    def test_result_shape_and_value_unchanged(self):
        hw, _ = self._detect_counting()
        self.assertEqual(set(hw), {"ram_bytes", "cores", "vram_bytes", "storage_free_bytes"})
        self.assertEqual(hw["vram_bytes"], 17163091968 - 1073741824)  # 総量 − 使用量
        self.assertEqual(hw["ram_bytes"], LINUX_RAM)  # Linux の RAM は従来どおり
        self.assertIsNone(hw["storage_free_bytes"])

    # {"責務":{"test_read_amd_vram_matches_wrappers":"read_amd_vram の 1 回の読取りは、使用量・総量の単独の関数と同じ値を返す"}}
    def test_read_amd_vram_matches_wrappers(self):
        run = CountingRun(ROCM_OK)
        self.assertEqual(prof.read_amd_vram(run), (1073741824, 17163091968))
        self.assertEqual(run.calls, 1)
        self.assertEqual(prof.read_amd_vram_used(CountingRun(ROCM_OK)), 1073741824)
        self.assertEqual(prof.read_amd_vram_total(CountingRun(ROCM_OK)), 17163091968)
        self.assertEqual(prof.read_amd_vram(CountingRun("ERROR: no GPU\n")), (None, None))  # 形が違う
        self.assertEqual(prof.read_amd_vram(CountingRun(None)), (None, None))  # コマンドが無い


if __name__ == "__main__":
    unittest.main()
