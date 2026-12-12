# 重要度の分析（importance.py。U550）の試験。順位の決定性・再現性・不正入力の拒否・割り当ての上限を確かめる。
# {"責務":{"ImportanceTest":"channel_importance・rank_layers・plan_allocation・compare_importance の振る舞い"}}
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importance  # noqa: E402


# {"責務":{"_state":"二層の FFN（4 チャネル）の state を作る。層 0 は弱い重み・1 チャネル空き、層 1 は強い重み・2 チャネル空き"}}
def _state():
    s = {}
    for i, (scale, free) in enumerate([(1.0, [1]), (3.0, [0, 2])]):
        w1, w2 = torch.full((4, 3), scale), torch.full((3, 4), scale)
        for c in free:
            w1[c] = 0
            w2[:, c] = 0
        s[f"blocks.{i}.linear1.weight"], s[f"blocks.{i}.linear2.weight"] = w1, w2
    return s


class ImportanceTest(unittest.TestCase):
    # {"責務":{"test_scores_and_free":"空きのチャネルは 0 点で、空きの数が数えられる"}}
    def test_scores_and_free(self):
        rep = importance.layer_report(_state())
        self.assertEqual([r["free"] for r in rep], [1, 2])
        self.assertEqual(importance.channel_importance(_state())["layers"][0]["scores"][1], 0.0)

    # {"責務":{"test_rank_deterministic":"需要の大きい層が先で、何度やっても同じ順になる"}}
    def test_rank_deterministic(self):
        self.assertEqual(importance.rank_layers(_state())["order"], [1, 0])
        self.assertEqual(importance.rank_layers(_state()), importance.rank_layers(_state()))

    # {"責務":{"test_tie_breaks_by_index":"同点は層の順で並ぶ"}}
    def test_tie_breaks_by_index(self):
        s = _state()
        s2 = dict(s)
        s2["blocks.1.linear1.weight"] = s["blocks.0.linear1.weight"].clone()
        s2["blocks.1.linear2.weight"] = s["blocks.0.linear2.weight"].clone()
        self.assertEqual(importance.rank_layers(s2)["order"], [0, 1])

    # {"責務":{"test_allocation_within_limits":"割り当ては層の空きと予算の上限を超えない"}}
    def test_allocation_within_limits(self):
        full = importance.plan_allocation(_state())
        self.assertEqual(full, {"allocation": {1: 2, 0: 1}, "assigned": 3, "unassigned": 0})
        for b in range(0, 6):
            p = importance.plan_allocation(_state(), b)
            self.assertLessEqual(p["assigned"], b)
            self.assertEqual(p["assigned"] + p["unassigned"], b)
            for i, n in p["allocation"].items():
                self.assertLessEqual(n, [1, 2][i])
        self.assertEqual(importance.plan_allocation(_state(), 1)["allocation"], {1: 1})

    # {"責務":{"test_compare":"比較は層ごとの差と順位の変化を返す"}}
    def test_compare(self):
        a, b = _state(), _state()
        b["blocks.0.linear1.weight"] = b["blocks.0.linear1.weight"] * 10
        r = importance.compare_importance(a, b)
        self.assertGreater(r["delta_total"][0], 0)
        self.assertEqual(r["delta_total"][1], 0)
        self.assertTrue(r["order_changed"])
        self.assertFalse(importance.compare_importance(a, a)["order_changed"])

    # {"責務":{"test_rejects_bad_input":"空・不正な入力と非有限の重みを拒否する"}}
    def test_rejects_bad_input(self):
        for bad in ({}, None, {"x": torch.zeros(2)}):
            with self.assertRaises(ValueError):
                importance.channel_importance(bad)
        for b in (-1, 1.5, True, "3"):
            with self.assertRaises(ValueError):
                importance.plan_allocation(_state(), b)
        s = _state()
        s["blocks.0.linear1.weight"][0, 0] = float("nan")
        with self.assertRaises(ValueError):
            importance.channel_importance(s)
        with self.assertRaises(ValueError):
            importance.compare_importance(_state(), {k: v for k, v in _state().items() if "blocks.0" in k})


if __name__ == "__main__":
    unittest.main()
