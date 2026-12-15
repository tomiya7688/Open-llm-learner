# 学習率の候補を比べる（U3719）の試験。偽の評価関数で、最良の選択・同点の扱い・入力の検査を確かめる。
# {"責務":{"module":"pick_lr の最良の選択、同点は小さい学習率、候補と評価の入力の検査"}}
import unittest

import lr_search


def fake_eval(lr):
    # 学習率 0.01 を最良とする偽の評価（小さいほど良い）。
    return abs(lr - 0.01) * 100.0


class PickLrTest(unittest.TestCase):
    # {"責務":{"test_picks_lowest_score":"点数が最も小さい学習率を選び、scores に全候補を入れる"}}
    def test_picks_lowest_score(self):
        out = lr_search.pick_lr([0.001, 0.01, 0.1], fake_eval)
        self.assertEqual(out["best_lr"], 0.01)
        self.assertEqual(set(out["scores"]), {"0.001", "0.01", "0.1"})
        self.assertAlmostEqual(out["scores"]["0.01"], 0.0)

    # {"責務":{"test_tie_breaks_by_smaller_lr":"同点なら学習率の小さい方を選ぶ"}}
    def test_tie_breaks_by_smaller_lr(self):
        out = lr_search.pick_lr([0.1, 0.01, 0.001], lambda lr: 1.0)
        self.assertEqual(out["best_lr"], 0.001)

    # {"責務":{"test_accepts_eight_candidates":"候補 8 件までは受け付ける"}}
    def test_accepts_eight_candidates(self):
        cands = [0.1 * (i + 1) for i in range(8)]
        out = lr_search.pick_lr(cands, lambda lr: lr)
        self.assertEqual(out["best_lr"], min(cands))
        self.assertEqual(len(out["scores"]), 8)

    # {"責務":{"test_rejects_bad_candidates":"空・9 件以上・非正・重複・非数・bool を ValueError にする"}}
    def test_rejects_bad_candidates(self):
        bad = [
            [],
            [0.1 * (i + 1) for i in range(9)],
            [0.0, 0.1],
            [-0.1],
            [0.1, 0.1],
            [float("nan")],
            [float("inf")],
            ["0.1"],
            [True],
            "0.1",
        ]
        for cands in bad:
            with self.subTest(cands=cands):
                with self.assertRaises(ValueError):
                    lr_search.pick_lr(cands, fake_eval)

    # {"責務":{"test_rejects_bad_evaluate_result":"評価が呼べない時・点数が有限な実数でない時は ValueError にする"}}
    def test_rejects_bad_evaluate_result(self):
        with self.assertRaises(ValueError):
            lr_search.pick_lr([0.1], None)
        with self.assertRaises(ValueError):
            lr_search.pick_lr([0.1], lambda lr: float("nan"))
        with self.assertRaises(ValueError):
            lr_search.pick_lr([0.1], lambda lr: "bad")


if __name__ == "__main__":
    unittest.main()
