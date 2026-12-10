#!/usr/bin/env python3
# プリセット × 学習規則 × 境界の設定値の全組み合わせを、学習の検査（trainer.settings）で確かめる試験（U256）。
# {"責務":{"PresetMatrixTest":"全組み合わせが検査を通ること、境界の値（最小・最大・範囲外）が正しく受理・拒否されることを確かめる"},
#  "処理":["全プリセットと全規則の組を作る","境界の上書きを当てて、受理か拒否かを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import presets  # noqa: E402
import trainer  # noqa: E402

# 受理されるべき境界（最小の 1、学習率の直上）と、拒否されるべき値
ACCEPT = [{"steps": 1}, {"batch_size": 1}, {"context": 1024}, {"lr": 0.999}]
REFUSE = [{"steps": 0}, {"batch_size": 0}, {"lr": 0}, {"lr": -1e-3}, {"context": 1025},
          {"bogus": 1}]


class PresetMatrixTest(unittest.TestCase):
    # {"責務":{"PresetMatrixTest":"プリセットと規則の全組み合わせと境界の上書きを確かめる"},"処理":["組ごとに受理・拒否を見る"],"引数":[],"戻り値":[]}

    def test_accepted_boundaries_pass_for_every_combination(self):
        # どの組でも、受理される境界は検査を通り、recipe の id と設定が一致する
        for p in presets.PRESETS:
            for r in presets.RULES:
                for over in ACCEPT:
                    with self.subTest(preset=p["id"], rule=r["id"], override=over):
                        res = presets.preset_apply({"preset": p["id"], "rule": r["id"], "overrides": over})
                        cfg = trainer.settings({"recipe": res["recipe"]})
                        for key, value in over.items():
                            self.assertEqual(cfg[key], value)

    def test_refused_values_fail_for_every_combination(self):
        # どの組でも、範囲外・未知のキーは InputError で拒否する
        for p in presets.PRESETS:
            for r in presets.RULES:
                for over in REFUSE:
                    with self.subTest(preset=p["id"], rule=r["id"], override=over):
                        with self.assertRaises(trainer.InputError):
                            presets.preset_apply({"preset": p["id"], "rule": r["id"], "overrides": over})

    def test_heads_must_divide_d_model_only_for_transformers(self):
        # 注意の頭の割り切れは Transformer の組だけで検査する（GRU・LSTM は頭を使わない）
        for p in presets.PRESETS:
            with self.subTest(preset=p["id"]):
                over = {"n_head": 5, "d_model": 64}
                if p["settings"]["arch"] == "transformer":
                    with self.assertRaises(trainer.InputError):
                        presets.preset_apply({"preset": p["id"], "overrides": over})
                else:
                    presets.preset_apply({"preset": p["id"], "overrides": over})


if __name__ == "__main__":
    unittest.main()
