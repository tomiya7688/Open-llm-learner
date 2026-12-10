#!/usr/bin/env python3
# int8 の保存（U269b）の往復を確かめる試験。
# {"責務":{"Int8StoreTest":"行ごとの int8 の誤差が scale の半分以内であること、全部 0 の行を拒否せず戻すこと、保存と読込みの往復、記録の形式"},
#  "処理":["ランダムな行列の誤差を見る","全部 0 の行を見る","保存して読み直し、記録の形式を見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import int8_store  # noqa: E402


class Int8StoreTest(unittest.TestCase):
    def test_error_is_within_half_a_step(self):
        # {"責務":{"test_error_is_within_half_a_step":"行ごとの量子化の誤差が scale の半分以内に収まる"}}
        g = torch.Generator().manual_seed(0)
        w = torch.randn(8, 16, generator=g)
        q, scale = int8_store.quantize_tensor(w)
        back = q.float() * scale.unsqueeze(1)
        self.assertTrue(torch.all((back - w).abs() <= scale.unsqueeze(1) / 2 + 1e-6))
        self.assertEqual(q.dtype, torch.int8)

    def test_zero_row_round_trips(self):
        # {"責務":{"test_zero_row_round_trips":"全部 0 の行は scale 1 で、0 に戻る"}}
        w = torch.zeros(2, 4)
        w[1] = torch.tensor([1.0, -2.0, 0.5, 0.0])
        q, scale = int8_store.quantize_tensor(w)
        self.assertEqual(float(scale[0]), 1.0)
        self.assertTrue(torch.all(q[0] == 0))

    def test_save_load_round_trip_and_record(self):
        # {"責務":{"test_save_load_round_trip_and_record":"保存して読み直すと誤差が記録と一致し、2 次元以外は fp32 のまま残る"}}
        with tempfile.TemporaryDirectory() as d:
            state = {"a.weight": torch.randn(4, 8), "b.bias": torch.randn(8)}
            rec = int8_store.save(d, state, src_bytes=1234)
            self.assertEqual(rec["format"], int8_store.FORMAT)
            self.assertEqual(rec["source_bytes"], 1234)
            with open(Path(d) / int8_store.RECORD, encoding="utf-8") as f:
                self.assertEqual(json.load(f)["max_abs_error"], rec["max_abs_error"])
            back = int8_store.load(Path(d) / int8_store.WEIGHTS)
            self.assertTrue(torch.equal(back["b.bias"], state["b.bias"]))
            err = max((back[k] - state[k]).abs().max().item() for k in state if state[k].dim() == 2)
            self.assertAlmostEqual(err, rec["max_abs_error"], places=6)


if __name__ == "__main__":
    unittest.main()
