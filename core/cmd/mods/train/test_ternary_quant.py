"""ternary_quant モジュールの単体試験。標準ライブラリの unittest のみを使う。"""

import unittest

from ternary_quant import (
    dequantize_ternary,
    memory_bytes,
    pack_bits,
    quantization_error,
    quantize_ternary,
    ste_grad,
    unpack_bits,
)


# {"責務":"三値量子化・符号化・メモリ見積もりの仕様を確かめる試験群","処理":["量子化の既知値と境界を確認する","異常入力の例外を確認する","復元・誤差・STE・符号化・メモリ見積もりを確認する"],"引数":{},"戻り値":"なし（unittest.TestCase）","エラー":"仕様と異なる場合は unittest の失敗として報告する"}
class TernaryQuantTest(unittest.TestCase):

    # {"責務":"既知の重みが期待どおりの三値とスケールに量子化されることを確認する","処理":["閾値の内外にある値を含む重みを量子化する","値とスケールを期待値と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_quantize_known_values(self):
        q = quantize_ternary([1.0, -1.0, 0.1, -0.1, 0.9])
        self.assertEqual(q["values"], [1, -1, 0, 0, 1])
        self.assertAlmostEqual(q["scale"], 0.62)

    # {"責務":"閾値ちょうどの値が 0 に量子化されることを確認する","処理":["閾値が 1.0 となる重み [1.0, 3.0] を量子化する","閾値と等しい要素が 0 になることを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_quantize_threshold_boundary_is_zero(self):
        q = quantize_ternary([1.0, 3.0])
        self.assertEqual(q["values"], [0, 1])
        self.assertAlmostEqual(q["scale"], 2.0)

    # {"責務":"全要素が 0 の重みはスケール 0 かつ全て 0 になることを確認する","処理":["全て 0 の重みを量子化する","値とスケールを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_quantize_all_zero(self):
        q = quantize_ternary([0.0, 0.0, 0.0])
        self.assertEqual(q, {"values": [0, 0, 0], "scale": 0.0})

    # {"責務":"リスト以外の入力で TypeError になることを確認する","処理":["文字列とタプルを渡す","TypeError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_quantize_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            quantize_ternary("abc")
        with self.assertRaises(TypeError):
            quantize_ternary((1.0, 2.0))

    # {"責務":"空の重みを拒否することを確認する","処理":["空リストを量子化する","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_quantize_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            quantize_ternary([])

    # {"責務":"bool と数値以外の要素を拒否することを確認する","処理":["bool を含むリストと文字列を含むリストを渡す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_quantize_rejects_bool_and_non_number(self):
        with self.assertRaises(ValueError):
            quantize_ternary([True, 1.0])
        with self.assertRaises(ValueError):
            quantize_ternary(["a"])

    # {"責務":"NaN と無限大を拒否することを確認する","処理":["NaN を含むリストと無限大を含むリストを渡す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_quantize_rejects_nan_and_inf(self):
        with self.assertRaises(ValueError):
            quantize_ternary([float("nan"), 1.0])
        with self.assertRaises(ValueError):
            quantize_ternary([float("inf"), 1.0])

    # {"責務":"復元値の長さと各値が三値 × スケールになることを確認する","処理":["重みを量子化して復元する","長さと要素ごとの値を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_dequantize_round_trip_shape(self):
        weights = [1.0, -2.0, 0.1]
        q = quantize_ternary(weights)
        restored = dequantize_ternary(q)
        self.assertEqual(len(restored), len(weights))
        for v, r in zip(q["values"], restored):
            self.assertAlmostEqual(r, v * q["scale"])

    # {"責務":"キーが欠けている、または余分な場合に ValueError になることを確認する","処理":["scale がない辞書と余分なキーを持つ辞書を渡す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_dequantize_invalid_keys(self):
        with self.assertRaises(ValueError):
            dequantize_ternary({"values": [1]})
        with self.assertRaises(ValueError):
            dequantize_ternary({"values": [1], "scale": 1.0, "extra": 0})

    # {"責務":"三値以外の値（2、bool、1.0）を拒否することを確認する","処理":["不正な values を持つ辞書を順に渡す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_dequantize_invalid_values(self):
        for bad in ([2], [True], [1.0]):
            with self.assertRaises(ValueError):
                dequantize_ternary({"values": bad, "scale": 1.0})

    # {"責務":"辞書以外の入力で TypeError になることを確認する","処理":["リストを渡す","TypeError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_dequantize_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            dequantize_ternary([1, 0])

    # {"責務":"量子化誤差が手計算の平均二乗誤差と一致することを確認する","処理":["[1.0, 3.0] を量子化して誤差を求める","期待値 1.0 と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_quantization_error_value(self):
        weights = [1.0, 3.0]
        q = quantize_ternary(weights)
        # 復元値は [0.0, 2.0] のため、誤差は ((1)^2 + (1)^2) / 2 = 1.0。
        self.assertAlmostEqual(quantization_error(weights, q), 1.0)

    # {"責務":"重みが全て 0 の場合に誤差が 0 になることを確認する","処理":["全て 0 の重みを量子化する","誤差を 0.0 と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_quantization_error_zero_for_all_zero(self):
        weights = [0.0, 0.0]
        self.assertAlmostEqual(quantization_error(weights, quantize_ternary(weights)), 0.0)

    # {"責務":"重みと量子化結果の長さが違う場合に ValueError になることを確認する","処理":["長さ 2 の重みと長さ 1 の量子化結果を渡す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_quantization_error_length_mismatch(self):
        q = quantize_ternary([1.0])
        with self.assertRaises(ValueError):
            quantization_error([1.0, 2.0], q)

    # {"責務":"STE がクリップ範囲内の要素にだけ勾配を通すことを確認する","処理":["クリップ 1.0 で勾配を計算する","範囲内は勾配を通し、範囲外は 0 になることを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_ste_grad_clip(self):
        grad = ste_grad([0.5, -2.0, 1.0], [1.0, 2.0, 3.0], 1.0)
        self.assertEqual(grad, [1.0, 0.0, 3.0])

    # {"責務":"クリップ値が正の数でない場合に ValueError になることを確認する","処理":["0、負数、bool をクリップ値として渡す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_ste_grad_invalid_clip(self):
        for bad in (0, -1.0, True):
            with self.assertRaises(ValueError):
                ste_grad([1.0], [1.0], bad)

    # {"責務":"重みと勾配の長さが違う場合に ValueError になることを確認する","処理":["長さ 1 の重みと長さ 2 の勾配を渡す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_ste_grad_length_mismatch(self):
        with self.assertRaises(ValueError):
            ste_grad([1.0], [1.0, 2.0], 1.0)

    # {"責務":"長さ 1 の三値を詰めて戻すと元に戻ることを確認する","処理":["[1] を詰めて 1 バイトになることを確認する","取り出して元の値と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_pack_unpack_length_1(self):
        packed = pack_bits([1])
        self.assertEqual(len(packed), 1)
        self.assertEqual(unpack_bits(packed, 1), [1])

    # {"責務":"長さ 4 の三値を 1 バイトに詰め、符号化の位置と往復を確認する","処理":["[1, -1, 0, 1] を詰めて期待バイト 73 と比べる","取り出して元の値と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_pack_unpack_length_4(self):
        values = [1, -1, 0, 1]
        packed = pack_bits(values)
        # 符号は 1, 2, 0, 1。先頭が下位ビットなので 1 + 2*4 + 0 + 1*64 = 73。
        self.assertEqual(packed, bytes([73]))
        self.assertEqual(unpack_bits(packed, 4), values)

    # {"責務":"長さ 5 の三値が 2 バイトに詰められ、往復で元に戻ることを確認する","処理":["長さ 5 の三値を詰めてバイト数を確認する","取り出して元の値と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_pack_unpack_length_5(self):
        values = [0, 1, -1, 0, -1]
        packed = pack_bits(values)
        self.assertEqual(len(packed), 2)
        self.assertEqual(unpack_bits(packed, 5), values)

    # {"責務":"データが短い場合に unpack_bits が ValueError になることを確認する","処理":["空のデータで 1 要素を取り出す","1 バイトで 5 要素を取り出す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_unpack_short_data_raises(self):
        with self.assertRaises(ValueError):
            unpack_bits(b"", 1)
        with self.assertRaises(ValueError):
            unpack_bits(b"\x00", 5)

    # {"責務":"pack_bits が三値以外の値を拒否することを確認する","処理":["値 2 を含むリストを渡す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_pack_rejects_non_ternary(self):
        with self.assertRaises(ValueError):
            pack_bits([0, 2])

    # {"責務":"符号 3 を含むデータを unpack_bits が拒否することを確認する","処理":["下位 2 ビットが 3 のバイトを渡す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_unpack_rejects_invalid_code(self):
        with self.assertRaises(ValueError):
            unpack_bits(b"\x03", 1)

    # {"責務":"パラメータ数からメモリ見積もりが正しく計算されることを確認する","処理":["0、5、8、1000 のパラメータ数で見積もる","fp16 と ternary_packed の値を期待値と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致の場合は失敗"}
    def test_memory_bytes_values(self):
        self.assertEqual(memory_bytes(0), {"fp16": 0, "ternary_packed": 0})
        # 5 要素は 10 ビットなので、切り上げて 2 バイト。
        self.assertEqual(memory_bytes(5), {"fp16": 10, "ternary_packed": 2})
        self.assertEqual(memory_bytes(8), {"fp16": 16, "ternary_packed": 2})
        self.assertEqual(memory_bytes(1000), {"fp16": 2000, "ternary_packed": 250})

    # {"責務":"負の数と bool のパラメータ数を memory_bytes が拒否することを確認する","処理":["-1 と True を渡す","ValueError を期待する"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗"}
    def test_memory_bytes_rejects_invalid(self):
        with self.assertRaises(ValueError):
            memory_bytes(-1)
        with self.assertRaises(ValueError):
            memory_bytes(True)


if __name__ == "__main__":
    unittest.main()
