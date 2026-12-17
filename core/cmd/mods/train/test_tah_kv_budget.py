# tah_kv_budget の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"層ごとの KV バイト数の計算を、正常・境界・不正の入力で試験する"}}
import unittest

from tah_kv_budget import kv_bytes


class KvBytesTest(unittest.TestCase):
    # {"責務":{"KvBytesTest":"kv_bytes の計算結果と入力の検査を試験する"}}

    # 正常な例: M 3 層と G 1 層の合計を、手計算の値と比べる
    def test_normal_mixed_layers(self):
        # M: 2×8×8×4 = 512 バイト × 3 = 1536、G: 1024×16×32bit/8 = 32768 バイト
        result = kv_bytes(["M", "M", "M", "G"], 1024, 256, 2, 8, 8, 8)
        self.assertEqual(result["per_type"], {"M": 1536, "W": 0, "G": 32768})
        self.assertEqual(result["total"], 34304)

    # 正常な例: W 層は文脈長が窓より短い時、文脈長で数える（100 × 16 × 32bit / 8 = 6400）
    def test_window_layer_uses_context_when_shorter(self):
        result = kv_bytes(["W"], 100, 256, 2, 8, 16, 16)
        self.assertEqual(result["per_type"]["W"], 6400)
        self.assertEqual(result["total"], 6400)

    # 境界: 窓が文脈長より短い時は窓で数える（64 × 16 × 32bit / 8 = 4096）
    def test_window_layer_uses_window_when_shorter(self):
        result = kv_bytes(["W"], 1000, 64, 2, 8, 16, 16)
        self.assertEqual(result["total"], 4096)

    # 境界: M 層は文脈長に依らず同じ（状態は固定サイズ）
    def test_memory_layer_ignores_context(self):
        short = kv_bytes(["M"], 10, 64, 2, 8, 8, 8, state_dtype_bytes=2)
        long = kv_bytes(["M"], 100000, 64, 2, 8, 8, 8, state_dtype_bytes=2)
        self.assertEqual(short["total"], long["total"])
        self.assertEqual(short["total"], 2 * 8 * 8 * 2)

    # 境界: 1 ビットの端数は切り上げる（12bit = 1.5 バイト → 2 バイト）
    def test_fractional_bytes_round_up(self):
        self.assertEqual(kv_bytes(["G"], 1, 1, 1, 1, 8, 4)["total"], 2)

    # 境界: 文脈長や窓が 0 なら、その層は 0 バイト
    def test_zero_context_gives_zero(self):
        self.assertEqual(kv_bytes(["W", "G"], 0, 0, 2, 8, 4, 4)["total"], 0)

    # 不正: 層の種類が M・W・G 以外、または層が空なら ValueError
    def test_invalid_layer_kind_or_empty_raises(self):
        with self.assertRaises(ValueError):
            kv_bytes(["X"], 10, 10, 2, 8, 8, 8)
        with self.assertRaises(ValueError):
            kv_bytes([], 10, 10, 2, 8, 8, 8)

    # 不正: bits が 4・8・16 以外は ValueError、bool は TypeError
    def test_invalid_bits_raise(self):
        with self.assertRaises(ValueError):
            kv_bytes(["G"], 10, 10, 2, 8, 3, 8)
        with self.assertRaises(TypeError):
            kv_bytes(["G"], 10, 10, 2, 8, True, 8)

    # 不正: 負の値は ValueError、整数でない値は TypeError
    def test_negative_and_non_int_raise(self):
        with self.assertRaises(ValueError):
            kv_bytes(["G"], -1, 10, 2, 8, 8, 8)
        with self.assertRaises(TypeError):
            kv_bytes(["G"], 10.0, 10, 2, 8, 8, 8)

    # 不正: layers が一覧でない（文字列など）時は TypeError
    def test_layers_must_be_list_or_tuple(self):
        with self.assertRaises(TypeError):
            kv_bytes("MG", 10, 10, 2, 8, 8, 8)


if __name__ == "__main__":
    unittest.main()
