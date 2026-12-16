# gpu_yield_read の試験。nvidia-smi を実行せず、出力の文字列だけを入力にして確かめる。
# {"責務":{"module":"空き VRAM の読取りと GPU の有無の判定が、空・不正・None の入力で例外を出さず None・False を返すことを確かめる"},
#  "処理":["文字列を直接渡して関数を呼ぶ","外部のプロセスは呼ばない"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","外部":"なし"}}
import unittest

import gpu_yield_read


# {"責務":{"GpuYieldReadTest":"CSV の読取り・見出しの扱い・空と不正の入力・GPU の有無を確かめる"},"引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
class GpuYieldReadTest(unittest.TestCase):
    # {"責務":{"test_single_gpu_numbers_only":"数字だけの一行の出力から空き MiB を読む"}}
    def test_single_gpu_numbers_only(self):
        self.assertEqual(gpu_yield_read.read_free_vram_mb("6144\n"), 6144)

    # {"責務":{"test_header_line_is_skipped":"「memory.free [MiB]」の見出しを飛ばして値を読む"}}
    def test_header_line_is_skipped(self):
        self.assertEqual(gpu_yield_read.read_free_vram_mb("memory.free [MiB]\n4096 MiB\n"), 4096)

    # {"責務":{"test_multiple_gpus_returns_largest_free":"複数の GPU は一番大きい空き容量を返す"}}
    def test_multiple_gpus_returns_largest_free(self):
        self.assertEqual(gpu_yield_read.read_free_vram_mb("1000\n8000\n512\n"), 8000)

    # {"責務":{"test_empty_inputs_return_none":"空・空白だけ・None の入力は None を返し、例外を出さない"}}
    def test_empty_inputs_return_none(self):
        for value in ["", "   \n\n", None]:
            with self.subTest(value=value):
                self.assertIsNone(gpu_yield_read.read_free_vram_mb(value))
                self.assertFalse(gpu_yield_read.gpu_present(value))

    # {"責務":{"test_unparsable_returns_none":"数字でない出力は None を返し、例外を出さない"}}
    def test_unparsable_returns_none(self):
        for value in ["No devices were found\n", "[N/A]\n", "abc,def\n", "memory.free [MiB]\n"]:
            with self.subTest(value=value):
                self.assertIsNone(gpu_yield_read.read_free_vram_mb(value))
                self.assertFalse(gpu_yield_read.gpu_present(value))

    # {"責務":{"test_gpu_present_true_when_numbers_exist":"数字の行が一つでもあれば GPU ありと判定する"}}
    def test_gpu_present_true_when_numbers_exist(self):
        self.assertTrue(gpu_yield_read.gpu_present("memory.free [MiB]\n2048\n"))

    # {"責務":{"test_non_string_input_does_not_raise":"文字列でない入力（数値）も例外を出さず None を返す"}}
    def test_non_string_input_does_not_raise(self):
        self.assertIsNone(gpu_yield_read.read_free_vram_mb(12345))
        self.assertFalse(gpu_yield_read.gpu_present(12345))


if __name__ == "__main__":
    unittest.main()
