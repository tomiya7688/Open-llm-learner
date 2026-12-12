#!/usr/bin/env python3
# 疎な量子化の保存（U551）の試験。往復の誤差・ゼロの割合・しきい値・空と全ゼロ・不正な入力の拒否を確かめる。
# {"責務":{"SparseQuantTest":"位置と量子化値の保存と読み戻しが正しく、不正な入力が InputError で拒否されることを確かめる"},
#  "処理":["往復の誤差が 1 ブロックの scale の半分以内に収まることを確かめる","ゼロの割合としきい値の処理を確かめる","空・全ゼロ・NaN・無限大・形の不一致・壊れた保存形式を拒否することを確かめる","ファイルへの保存と読み戻しを確かめる","疎な保存が密な保存より小さいことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import math
import os
import sys
import tempfile
import unittest

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import sparse_quant  # noqa: E402
from sparse_quant import InputError  # noqa: E402


# {"責務":{"SparseQuantTest":"疎な量子化の保存と読み戻し・入力の拒否を試験する"},
#  "処理":["各試験が独立に動くように、乱数の種を固定して小さいテンソルを作る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"save_sparse の試験だけ一時フォルダに書く"}}
class SparseQuantTest(unittest.TestCase):

    # {"責務":{"setUp":"各試験の前に乱数の種を固定する"},"処理":["torch の乱数の種を 0 にする"],"引数":[],"戻り値":[]}
    def setUp(self):
        torch.manual_seed(0)

    # {"責務":{"_sparse_tensor":"指定の割合だけ 0 にした、乱数の浮動小数点テンソルを作る"},
    #  "引数":{"shape":"形","zero_ratio":"0 にする要素の割合（0 以上 1 未満）"},"戻り値":{"tensor":"fp32 のテンソル"}}
    def _sparse_tensor(self, shape, zero_ratio):
        t = torch.randn(shape)
        mask = torch.rand(shape) < zero_ratio
        t[mask] = 0.0
        return t

    # {"責務":{"test_round_trip_error_within_scale":"往復の誤差が、ブロックの scale の半分（丸めの誤差）を超えないことを確かめる"},
    #  "処理":["0 を含む乱数テンソルを保存形式にし、密に戻す","要素ごとの誤差を、その要素のブロックの最大絶対値 / 127 と比べる"]}
    def test_round_trip_error_within_scale(self):
        t = self._sparse_tensor((7, 33), 0.4)
        enc = sparse_quant.encode(t)
        back = sparse_quant.decode(enc)
        self.assertEqual(tuple(back.shape), tuple(t.shape))
        self.assertEqual(back.dtype, torch.float32)
        # 0 の位置は 0 のまま。0 でない位置は、量子化で 0 に丸まることがあるため、保存された位置の数で確かめる
        self.assertTrue(bool((back[t == 0] == 0).all()))
        self.assertEqual(enc["indices"].numel(), int((t != 0).sum()))
        flat, got = t.reshape(-1), back.reshape(-1)
        nz = torch.nonzero(flat != 0, as_tuple=False).reshape(-1)
        values = flat[nz]
        # 各要素のブロックの最大絶対値（非ゼロ要素だけで決まる）
        for start in range(0, nz.numel(), sparse_quant.BLOCK):
            chunk = values[start:start + sparse_quant.BLOCK]
            bound = float(chunk.abs().max()) / sparse_quant.QMAX
            err = (got[nz[start:start + sparse_quant.BLOCK]] - chunk).abs().max()
            self.assertLessEqual(float(err), bound * 0.5 + 1e-6)

    # {"責務":{"test_round_trip_keeps_exact_zeros_and_shape":"形が 1 次元・3 次元でも密に戻り、0 の要素が 0 のまま残ることを確かめる"}}
    def test_round_trip_keeps_exact_zeros_and_shape(self):
        for shape in [(5,), (2, 3, 4), (32,), (33,)]:
            t = self._sparse_tensor(shape, 0.5)
            back = sparse_quant.decode(sparse_quant.encode(t))
            self.assertEqual(tuple(back.shape), shape)
            self.assertTrue(bool((back[t == 0] == 0).all()))

    # {"責務":{"test_zero_ratio":"0 の割合が正しく計算され、全ゼロは 1、ゼロが無いものは 0 になることを確かめる"}}
    def test_zero_ratio(self):
        self.assertAlmostEqual(sparse_quant.zero_ratio(torch.tensor([0.0, 0.0, 1.0, 2.0])), 0.5)
        self.assertEqual(sparse_quant.zero_ratio(torch.zeros(3, 4)), 1.0)
        self.assertEqual(sparse_quant.zero_ratio(torch.ones(2, 2)), 0.0)

    # {"責務":{"test_apply_threshold":"しきい値未満の絶対値がゼロになり、元のテンソルは変わらないことを確かめる"}}
    def test_apply_threshold(self):
        t = torch.tensor([-0.5, -0.01, 0.0, 0.01, 0.5])
        before = t.clone()
        out = sparse_quant.apply_threshold(t, 0.1)
        self.assertEqual(out.tolist(), [-0.5, 0.0, 0.0, 0.0, 0.5])
        self.assertTrue(torch.equal(t, before))
        self.assertEqual(out.shape, t.shape)
        # しきい値 0 は、0 以外の値を残す
        self.assertTrue(torch.equal(sparse_quant.apply_threshold(t, 0.0), t))

    # {"責務":{"test_threshold_then_encode_counts_nonzero":"しきい値を指定した保存で、残る位置の数がしきい値以上の要素数と一致することを確かめる"}}
    def test_threshold_then_encode_counts_nonzero(self):
        t = torch.tensor([0.02, -0.3, 0.0, 0.9, -0.05, 0.4])
        enc = sparse_quant.encode(t, threshold=0.1)
        self.assertEqual(enc["indices"].numel(), 3)
        back = sparse_quant.decode(enc)
        self.assertEqual(sparse_quant.zero_ratio(back), 0.5)

    # {"責務":{"test_all_zero_tensor":"全ゼロのテンソルは、位置・量子化値が空で、密に戻すと全ゼロになることを確かめる"}}
    def test_all_zero_tensor(self):
        t = torch.zeros(4, 5)
        enc = sparse_quant.encode(t)
        self.assertEqual(enc["indices"].numel(), 0)
        self.assertEqual(enc["q"].numel(), 0)
        self.assertEqual(enc["scales"].numel(), 0)
        self.assertEqual(sparse_quant.byte_size(enc), 0)
        self.assertTrue(torch.equal(sparse_quant.decode(enc), t))

    # {"責務":{"test_index_dtype":"位置の型が int32 で、要素数に応じた範囲にあることを確かめる"}}
    def test_index_dtype(self):
        enc = sparse_quant.encode(torch.tensor([1.0, 0.0, 2.0]))
        self.assertEqual(enc["indices"].dtype, torch.int32)
        self.assertEqual(enc["indices"].tolist(), [0, 2])
        self.assertEqual(enc["q"].dtype, torch.int8)
        self.assertEqual(enc["scales"].dtype, torch.float16)

    # {"責務":{"test_zero_ratio_and_size_for_sparse":"ゼロが多いときは、疎な保存が密な fp32 より小さくなることを確かめる"}}
    def test_zero_ratio_and_size_for_sparse(self):
        t = self._sparse_tensor((64, 64), 0.9)
        enc = sparse_quant.encode(t)
        dense_bytes = t.numel() * t.element_size()
        self.assertLess(sparse_quant.byte_size(enc), dense_bytes)
        self.assertGreater(sparse_quant.zero_ratio(t), 0.8)

    # {"責務":{"test_rejects_bad_tensor_inputs":"空・NaN・無限大・整数型・テンソルでない入力を InputError で拒否することを確かめる"}}
    def test_rejects_bad_tensor_inputs(self):
        bad = [torch.zeros(0), torch.tensor([1.0, float("nan")]), torch.tensor([float("inf")]),
               torch.tensor([1, 2]), [1.0, 2.0], None]
        for value in bad:
            with self.subTest(value=value):
                with self.assertRaises(InputError):
                    sparse_quant.encode(value)
                with self.assertRaises(InputError):
                    sparse_quant.zero_ratio(value)

    # {"責務":{"test_rejects_bad_threshold":"負・NaN・無限大・真偽値・数でないしきい値を InputError で拒否することを確かめる"}}
    def test_rejects_bad_threshold(self):
        t = torch.tensor([1.0, 0.0])
        for th in [-0.1, float("nan"), float("inf"), True, "0.1", None]:
            with self.subTest(threshold=th):
                with self.assertRaises(InputError):
                    sparse_quant.encode(t, threshold=th)
                with self.assertRaises(InputError):
                    sparse_quant.apply_threshold(t, th)

    # {"責務":{"test_rejects_shape_mismatch":"decode の shape が保存された形と合わない時に拒否することを確かめる"}}
    def test_rejects_shape_mismatch(self):
        enc = sparse_quant.encode(torch.ones(2, 3))
        self.assertEqual(tuple(sparse_quant.decode(enc, shape=[2, 3]).shape), (2, 3))
        with self.assertRaises(InputError):
            sparse_quant.decode(enc, shape=[3, 2])
        with self.assertRaises(InputError):
            sparse_quant.decode(enc, shape=[6])

    # {"責務":{"test_rejects_corrupt_encoded":"形式名・長さ・位置の範囲・順序が壊れた保存形式を InputError で拒否することを確かめる"}}
    def test_rejects_corrupt_encoded(self):
        base = sparse_quant.encode(torch.tensor([1.0, 0.0, 2.0, 3.0]))

        def mutated(**changes):
            # 基になる保存形式の一部だけを差し替えたコピーを作る
            enc = dict(base)
            enc.update(changes)
            return enc

        cases = [
            "not a dict",
            mutated(format="other"),
            mutated(indices=torch.tensor([0, 1, 9], dtype=torch.int32)),
            mutated(indices=torch.tensor([2, 0, 3], dtype=torch.int32), q=torch.ones(3, dtype=torch.int8)),
            mutated(q=torch.ones(1, dtype=torch.int8)),
            mutated(scales=torch.ones(2, dtype=torch.float16)),
            mutated(numel=5),
            mutated(q=torch.ones(3, dtype=torch.float32)),
        ]
        for enc in cases:
            with self.subTest(enc=type(enc).__name__):
                with self.assertRaises(InputError):
                    sparse_quant.decode(enc)

    # {"責務":{"test_save_and_load_round_trip":"ファイルに保存して読み戻すと、同じ密なテンソルに戻ることを確かめる"}}
    def test_save_and_load_round_trip(self):
        t = self._sparse_tensor((6, 7), 0.6)
        enc = sparse_quant.encode(t)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, sparse_quant.SAVE_FILE)
            sparse_quant.save_sparse(enc, path)
            self.assertTrue(os.path.isfile(path))
            loaded = sparse_quant.load_sparse(path)
        self.assertTrue(torch.equal(sparse_quant.decode(loaded), sparse_quant.decode(enc)))

    # {"責務":{"test_save_rejects_bad_format":"不正な保存形式は、ファイルを書かずに InputError で拒否することを確かめる"}}
    def test_save_rejects_bad_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "x.pt")
            with self.assertRaises(InputError):
                sparse_quant.save_sparse({"format": "bad"}, path)
            self.assertFalse(os.path.exists(path))

    # {"責務":{"test_single_element_and_negative_values":"要素が 1 つの場合と負の値のみの場合も往復できることを確かめる"}}
    def test_single_element_and_negative_values(self):
        t = torch.tensor([-2.5])
        back = sparse_quant.decode(sparse_quant.encode(t))
        self.assertLessEqual(abs(float(back[0]) - (-2.5)), 2.5 / sparse_quant.QMAX)
        t2 = torch.tensor([-1.0, 0.0, -3.0])
        back2 = sparse_quant.decode(sparse_quant.encode(t2))
        self.assertEqual(back2[1].item(), 0.0)
        self.assertTrue(math.isfinite(float(back2.sum())))


if __name__ == "__main__":
    unittest.main()
