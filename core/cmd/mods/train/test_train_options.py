# 学習の速さと軽さの設定（スレッド数・勾配の積み上げ・重みの共有・途中結果の再計算）の試験（U272〜U275）。
# 各設定が学習を壊さず、同じ重みなら結果が一致し、不正な値は入力の誤りになることを確かめる。
# {"責務":{"module":"threads・grad_accum・tie_weights・grad_checkpoint の受け付け、効果、不正値の拒否、進捗の tokens_per_second"}}
import math
import os
import tempfile
import unittest

import torch

import trainer

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 2, "n_head": 2, "context": 16,
        "steps": 12, "batch_size": 4, "log_every": 4, "device": "cpu"}


def _run(tmp, name, extra):
    data = os.path.join(tmp, "d.txt")
    if not os.path.exists(data):
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabcabd\n" * 60)
    req = dict(BASE, dataset=data, out_dir=os.path.join(tmp, name))
    req.update(extra)
    return trainer.OPS["train"](req)


class TrainOptionsTest(unittest.TestCase):
    # {"責務":{"test_grad_accum_and_threads_train_finitely":"勾配の積み上げとスレッド数の指定で学習が有限に終わる（U272）"}}
    def test_grad_accum_and_threads_train_finitely(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = _run(tmp, "m", {"grad_accum": 2, "threads": 2})
            self.assertTrue(math.isfinite(res["final_train_loss"]))
            self.assertEqual(torch.get_num_threads(), 2)
            torch.set_num_threads(4)  # 他の試験へ影響させないため、既定に近い値へ戻す

    # {"責務":{"test_tokens_per_second_is_reported":"進捗イベントに tokens_per_second が入り、正の値になる（U275）"}}
    def test_tokens_per_second_is_reported(self):
        events = []
        original = trainer.emit
        trainer.emit = lambda name, data: events.append((name, data))
        try:
            with tempfile.TemporaryDirectory() as tmp:
                _run(tmp, "m", {"grad_accum": 2})
        finally:
            trainer.emit = original
        progress = [d for n, d in events if n == "progress"]
        self.assertTrue(progress)
        self.assertGreater(progress[-1]["tokens_per_second"], 0)

    # {"責務":{"test_tied_weights_share_storage":"tie_weights の成果物は、埋め込みと出力層が同じ重みを持つ（U273）"}}
    def test_tied_weights_share_storage(self):
        with tempfile.TemporaryDirectory() as tmp:
            _run(tmp, "m", {"tie_weights": True})
            state = torch.load(os.path.join(tmp, "m", "model.pt"), map_location="cpu")
            self.assertTrue(torch.equal(state["tok.weight"], state["head.weight"]))
            m = trainer.make_model({"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2,
                                    "context": 16, "vocab_merges": 0, "tie_weights": True,
                                    "grad_checkpoint": False})
            self.assertIs(m.head.weight, m.tok.weight)  # 作り直した時も重みが共有される

    # {"責務":{"test_checkpointed_forward_matches_plain":"途中結果の再計算でも、損失と勾配が通常の計算と一致する（U274）"}}
    def test_checkpointed_forward_matches_plain(self):
        torch.manual_seed(0)
        plain = trainer.make_model({"arch": "transformer", "d_model": 32, "n_layer": 2, "n_head": 2,
                                    "context": 16, "vocab_merges": 0, "tie_weights": False,
                                    "grad_checkpoint": False})
        ckpt = trainer.make_model({"arch": "transformer", "d_model": 32, "n_layer": 2, "n_head": 2,
                                   "context": 16, "vocab_merges": 0, "tie_weights": False,
                                   "grad_checkpoint": True})
        ckpt.load_state_dict(plain.state_dict())
        plain.train()
        ckpt.train()
        x = torch.randint(0, 256, (2, 16))
        y = torch.randint(0, 256, (2, 16))
        losses = []
        for m in (plain, ckpt):
            m.zero_grad()
            out = m(x)
            loss = torch.nn.functional.cross_entropy(out.reshape(-1, out.shape[-1]), y.reshape(-1))
            loss.backward()
            losses.append(loss.item())
        self.assertAlmostEqual(losses[0], losses[1], places=5)
        g0 = plain.tok.weight.grad
        g1 = ckpt.tok.weight.grad
        self.assertTrue(torch.allclose(g0, g1, atol=1e-5))

    # {"責務":{"test_invalid_options_are_refused":"不正な threads・grad_accum・tie との LoRA 併用・transformer 以外の tie を入力の誤りにする（U272・U273）"}}
    def test_invalid_options_are_refused(self):
        bad = [{"threads": 100}, {"grad_accum": 0}, {"tie_weights": "yes"},
               {"tie_weights": True, "lora_rank": 2}, {"arch": "gru", "tie_weights": True},
               {"arch": "gru", "grad_checkpoint": True}]
        for extra in bad:
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(trainer.InputError):
                    _run(tmp, "m", extra)

    # {"責務":{"test_bf16_generation_matches_fp32_greedy_start":"bf16 の生成は語彙の範囲で有限に進み、最初の一語は fp32 と一致する（U277）"}}
    def test_bf16_generation_matches_fp32_greedy_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            _run(tmp, "m", {})
            model_dir = os.path.join(tmp, "m")
            base = {"model_dir": model_dir, "prompt": "abc", "max_new_tokens": 12, "temperature": 0,
                    "device": "cpu"}
            fp32 = trainer.OPS["generate"](dict(base, precision="fp32"))
            bf16 = trainer.OPS["generate"](dict(base, precision="bf16"))
            self.assertEqual(bf16["new_tokens"], 12)  # bf16 でも要求した個数だけ生成する
            self.assertEqual(fp32["continuation"][:1], bf16["continuation"][:1])

    # {"責務":{"test_unknown_generation_precision_is_refused":"推論の精度が fp32・bf16 以外なら入力の誤りになる（U277）"}}
    def test_unknown_generation_precision_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            _run(tmp, "m", {})
            with self.assertRaises(trainer.InputError):
                trainer.OPS["generate"]({"model_dir": os.path.join(tmp, "m"), "prompt": "a",
                                         "device": "cpu", "precision": "fp16"})


if __name__ == "__main__":
    unittest.main()
