# MoE の負荷偏り損失を学習の損失に足す処理（moe.with_aux、U581）の試験。
import unittest

import torch
import torch.nn.functional as F

import moe
import trainer

SPEC = {"experts": 4, "expert_hidden": 16, "top_k": 2}


# {"責務":{"MoeLossTest":"aux_coef が 0 なら損失は従来と同じ、正なら負荷損失の分だけ増えることを確かめる"}}
class MoeLossTest(unittest.TestCase):
    # {"責務":{"loss_of":"指定の aux_coef で moe モデルを作り、同じ入力で交差エントロピーと with_aux 後の損失を返す"},
    #  "引数":{"coef":"aux_coef"},"戻り値":{"r":"（モデル, 交差エントロピー, 足した後の損失）"}}
    def loss_of(self, coef):
        torch.manual_seed(0)
        spec = dict(SPEC, aux_coef=coef)
        cfg = trainer.settings({"arch": "moe", "d_model": 32, "n_layer": 2, "n_head": 4, "moe": spec})
        model = trainer.make_model(cfg)
        x = torch.randint(0, 256, (2, 8))
        y = torch.randint(0, 256, (2, 8))
        logits = model(x).float()
        ce = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
        return model, ce, moe.with_aux(model, ce)

    # {"責務":{"test_zero_coef_same":"aux_coef=0 の時は損失が従来（交差エントロピーのみ）と同じ"}}
    def test_zero_coef_same(self):
        _, ce, total = self.loss_of(0)
        self.assertIs(total, ce)

    # {"責務":{"test_positive_coef_adds":"aux_coef>0 の時は損失が aux_loss の分だけ増え、勾配が router に届く"}}
    def test_positive_coef_adds(self):
        model, ce, total = self.loss_of(0.5)
        aux = model.aux_loss()
        self.assertGreater(aux.item(), 0)
        self.assertGreater(total.item(), ce.item())
        self.assertAlmostEqual(total.item(), ce.item() + aux.item(), places=5)
        total.backward()
        self.assertIsNotNone(model.blocks[0].ffn.router.weight.grad)

    # {"責務":{"test_non_moe_unchanged":"aux_loss を持たないモデルでは損失を変えない"}}
    def test_non_moe_unchanged(self):
        loss = torch.tensor(1.5)
        self.assertIs(moe.with_aux(torch.nn.Linear(2, 2), loss), loss)


if __name__ == "__main__":
    unittest.main()
