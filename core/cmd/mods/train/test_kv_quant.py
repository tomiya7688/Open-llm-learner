# KV キャッシュの量子化（U531）の試験。既定（None）は従来と同じで、int8 は float との誤差が閾値以内、型の指定の検査を確かめる。
# {"責務":{"KvQuantTest":"量子化の往復誤差、生成の既定不変、int8 のロジット誤差、不正な指定の拒否"}}
import unittest

import torch

import trainer

CPU = torch.device("cpu")


class KvQuantTest(unittest.TestCase):
    # {"責務":{"test_roundtrip_error_small":"量子化して戻した値の誤差が、最大値の 1% 以内"}}
    def test_roundtrip_error_small(self):
        torch.manual_seed(0)
        t = torch.randn(2, 4, 10, 16)
        back = trainer._kv_dequant(trainer._kv_quant(t))
        self.assertLessEqual(float((back - t).abs().max()), float(t.abs().max()) * 0.01)
        zero = trainer._kv_dequant(trainer._kv_quant(torch.zeros(1, 1, 2, 4)))
        self.assertTrue(bool((zero == 0).all()))

    # {"責務":{"test_pack_is_int8_and_append_only":"保持する値は int8 で、新しい位置を足しても過去の量子化は変わらない"}}
    def test_pack_is_int8_and_append_only(self):
        torch.manual_seed(1)
        full = (torch.randn(1, 2, 5, 8), torch.randn(1, 2, 5, 8))
        p4 = trainer._kv_pack(None, tuple(t[:, :, :4] for t in full))
        p5 = trainer._kv_pack(p4, full)
        self.assertEqual(p5[0][0].dtype, torch.int8)
        self.assertTrue(torch.equal(p5[0][0][:, :, :4], p4[0][0]))
        self.assertEqual(p5[0][0].shape[2], 5)

    # {"責務":{"test_default_unchanged_and_int8_close":"None の生成は従来と同じ。int8 のロジットは float との差が閾値以内"}}
    def test_default_unchanged_and_int8_close(self):
        for make in (lambda: trainer.TransformerLM(d=32, layers=2, heads=4, ctx=64, vocab=40),
                     lambda: trainer.LlamaLM(32, 2, 4, 40, 2),
                     lambda: trainer.HybridLM(32, 2, 4, 40, 2)):
            torch.manual_seed(0)
            model = make().eval()
            ids = torch.randint(0, 40, (1, 24))
            with torch.no_grad():
                c_f, c_q, worst = [None] * 2, [None] * 2, 0.0
                for pos in range(24):
                    lf, c_f = trainer._step_cached(model, int(ids[0, pos]), pos, c_f, None, CPU)
                    lq, c_q = trainer._step_cached(model, int(ids[0, pos]), pos, c_q, "int8", CPU)
                    worst = max(worst, float((lf - lq).abs().max()))
            self.assertLess(worst, 0.05, type(model).__name__)
            gen = lambda: torch.Generator().manual_seed(0)
            a = list(trainer._sample_ids(model, [3, 7, 1], 64, 12, 0, gen(), CPU))
            b = list(trainer._sample_ids(model, [3, 7, 1], 64, 12, 0, gen(), CPU, kv_dtype=None))
            self.assertEqual(a, b)
            self.assertEqual(len(list(trainer._sample_ids(model, [3, 7, 1], 64, 12, 0, gen(), CPU, kv_dtype="int8"))), 12)

    # {"責務":{"test_rejects_bad_dtype":"未対応の型は拒否する"}}
    def test_rejects_bad_dtype(self):
        model = trainer.TransformerLM(d=32, layers=1, heads=4, ctx=16, vocab=40).eval()
        with self.assertRaises(ValueError):
            list(trainer._sample_ids(model, [1], 16, 2, 0, torch.Generator(), CPU, kv_dtype="int4"))


if __name__ == "__main__":
    unittest.main()
