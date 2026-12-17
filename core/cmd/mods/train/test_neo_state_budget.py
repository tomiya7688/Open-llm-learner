# neo_state_budget の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_state_budget import state_bytes, total_state_bytes


# {"責務":{"StateBytesTest":"state_bytes の式と不正な入力を確かめる"},
#  "処理":["M・S・W・G・A の式の値を確かめる","context が M と S に効かないことを確かめる","不正な種類・寸法が ValueError や TypeError になることを確かめる"]}
class StateBytesTest(unittest.TestCase):
    # 寸法は heads=2, head_dim=8, bytes_per_value=2 とする
    def setUp(self):
        self.dims = {"dim": 64, "heads": 2, "head_dim": 8, "bytes_per_value": 2}

    # 正常: M は heads*head_dim*head_dim*bytes の固定量（2*8*8*2 = 256）
    def test_m_is_fixed(self):
        self.assertEqual(state_bytes("M", context=100, **self.dims), 256)

    # 正常: S は heads*head_dim*16*bytes の固定量（2*8*16*2 = 512）
    def test_s_is_fixed(self):
        self.assertEqual(state_bytes("S", context=100, **self.dims), 512)

    # 正常: M と S は context に依存しない
    def test_m_and_s_ignore_context(self):
        self.assertEqual(state_bytes("M", context=0, **self.dims), 256)
        self.assertEqual(state_bytes("S", context=0, **self.dims), 512)

    # 正常: W は文脈長と窓の小さい方を使う（context=100 なら window=16 で 2*2*8*16*2 = 1024）
    def test_w_uses_window_when_context_is_long(self):
        self.assertEqual(state_bytes("W", context=100, **self.dims), 1024)

    # 正常: W は文脈長が窓より短い時、文脈長を使う（context=4 なら 2*2*8*4*2 = 256）
    def test_w_uses_context_when_context_is_short(self):
        self.assertEqual(state_bytes("W", context=4, **self.dims), 256)

    # 正常: G と A は文脈長の全体（context=10 なら 2*2*8*10*2 = 640）
    def test_g_and_a_use_full_context(self):
        self.assertEqual(state_bytes("G", context=10, **self.dims), 640)
        self.assertEqual(state_bytes("A", context=10, **self.dims), 640)

    # 空: 文脈長 0 の G と A は 0 バイト、窓の W も 0 バイト
    def test_zero_context_gives_zero(self):
        self.assertEqual(state_bytes("G", context=0, **self.dims), 0)
        self.assertEqual(state_bytes("W", context=0, **self.dims), 0)

    # 不正: 未知の種類は ValueError
    def test_unknown_kind_raises_value_error(self):
        with self.assertRaises(ValueError):
            state_bytes("X", context=10, **self.dims)
        with self.assertRaises(ValueError):
            state_bytes("MW", context=10, **self.dims)

    # 不正: 種類が文字列でなければ TypeError
    def test_non_string_kind_raises_type_error(self):
        with self.assertRaises(TypeError):
            state_bytes(1, context=10, **self.dims)

    # 不正: 負の文脈長は ValueError
    def test_negative_context_raises_value_error(self):
        with self.assertRaises(ValueError):
            state_bytes("G", context=-1, **self.dims)

    # 不正: 文字列の文脈長は TypeError（bool も TypeError）
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            state_bytes("G", context="10", **self.dims)
        with self.assertRaises(TypeError):
            state_bytes("G", context=True, **self.dims)

    # 不正: bytes_per_value が 0 は ValueError
    def test_zero_bytes_per_value_raises_value_error(self):
        dims = dict(self.dims, bytes_per_value=0)
        with self.assertRaises(ValueError):
            state_bytes("M", context=10, **dims)

    # 不正: 負の窓は ValueError
    def test_negative_window_raises_value_error(self):
        with self.assertRaises(ValueError):
            state_bytes("W", context=10, window=-1, **self.dims)


# {"責務":{"TotalStateBytesTest":"total_state_bytes の層ごとの量と合計、不正・空の入力を確かめる"},
#  "処理":["層ごとの量と合計が一致することを確かめる","空白の多い層構成でも 1 文字 1 層になることを確かめる","空や未知の文字が ValueError、型違いが TypeError になることを確かめる"]}
class TotalStateBytesTest(unittest.TestCase):
    # 正常: 層ごとの量の配列と、その合計を返す（M=256, W=640, G=640 で合計 1536）
    def test_per_layer_and_total(self):
        result = total_state_bytes("M W G", context=10, dim=64, heads=2, head_dim=8)
        self.assertEqual(result["per_layer"], [256, 640, 640])
        self.assertEqual(result["total"], 1536)

    # 正常: 語の区切りが複数の空白でも、1 文字ずつ層になる
    def test_extra_spaces_are_ignored(self):
        result = total_state_bytes("M  G", context=10, dim=64, heads=2, head_dim=8)
        self.assertEqual(result["per_layer"], [256, 640])
        self.assertEqual(result["total"], 896)

    # 空: 空文字列は層が無いので ValueError
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            total_state_bytes("", context=10, dim=64, heads=2, head_dim=8)

    # 空: 空白だけも ValueError
    def test_whitespace_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            total_state_bytes("  ", context=10, dim=64, heads=2, head_dim=8)

    # 不正: 未知の層の文字は ValueError
    def test_unknown_layer_raises_value_error(self):
        with self.assertRaises(ValueError):
            total_state_bytes("M X", context=10, dim=64, heads=2, head_dim=8)

    # 型違い: 文字列でなければ TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            total_state_bytes(None, context=10, dim=64, heads=2, head_dim=8)


if __name__ == "__main__":
    unittest.main()
