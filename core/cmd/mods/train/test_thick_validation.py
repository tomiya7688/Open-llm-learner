#!/usr/bin/env python3
# 分厚い検証（U571）の試験。
# {"責務":{"ThickValidationTest":"差の計算・生成サンプルの決定性・規則の合否・不正入力の拒否・保存処理への接続を確かめる"},
#  "処理":["純粋関数を直接呼ぶ","save_periodic_checkpoint に thick を渡して既定との違いを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thick_validation as tv  # noqa: E402
import trainer  # noqa: E402

CFG = {"checkpoint_keep_best": True, "checkpoint_keep_last": 5, "checkpoint_max_bytes": 0, "checkpoint_min_free_bytes": 0}


# {"責務":{"fake_generate":"種とプロンプトだけで決まる偽の生成関数"},"引数":{"prompt":"文頭","seed":"種","n":"長さ"},"戻り値":"文字列"}
def fake_generate(prompt, seed, n):
    return f"{prompt}-{seed}-ok"


class ThickValidationTest(unittest.TestCase):
    # {"責務":{"ThickValidationTest":"分厚い検証の各部を確かめる"},"引数":[],"戻り値":[]}

    # {"責務":{"test_gap":"差と比を計算し、不正な損失を拒否する"},"引数":[],"戻り値":[]}
    def test_gap(self):
        g = tv.generalization_gap(1.0, 1.5)
        self.assertAlmostEqual(g["gap"], 0.5)
        self.assertAlmostEqual(g["ratio"], 1.5)
        self.assertIsNone(tv.generalization_gap(0.0, 1.0)["ratio"])
        for bad in (float("nan"), float("inf"), -1.0, True, "1"):
            with self.assertRaises(trainer.InputError):
                tv.generalization_gap(bad, 1.0)

    # {"責務":{"test_deterministic":"同じ入力なら同じ生成サンプルになり、種が位置ごとに違う"},"引数":[],"戻り値":[]}
    def test_deterministic(self):
        cfg = tv.check_config({"prompts": ["a", "b"], "seed": 7})
        a = tv.sample_generations(fake_generate, cfg)
        b = tv.sample_generations(fake_generate, cfg)
        self.assertEqual(a, b)
        self.assertEqual([s["seed"] for s in a], [7, 8])
        with self.assertRaises(trainer.InputError):
            tv.sample_generations(lambda p, s, n: 1, cfg)

    # {"責務":{"test_rules_pass_and_reject":"規則の合格と拒否（長さ・禁止語・必須語・繰り返し）"},"引数":[],"戻り値":[]}
    def test_rules_pass_and_reject(self):
        cfg = {"prompts": ["a"], "rules": {"min_length": 4, "max_length": 20, "required_substrings": ["ok"],
                                           "forbidden_substrings": ["bad"], "max_repeat_ratio": 0.9}}
        r = tv.thick_validate(cfg, 1.0, 1.1, fake_generate)
        self.assertTrue(r["pass"])
        self.assertEqual(r["reasons"], [])
        r = tv.thick_validate(cfg, 1.0, 1.1, lambda p, s, n: "bad")
        self.assertFalse(r["pass"])
        names = {c["name"] for c in r["rule_checks"] if not c["pass"]}
        self.assertEqual(names, {"min_length", "required_substrings", "forbidden_substrings"})
        r = tv.thick_validate(cfg, 1.0, 1.1, lambda p, s, n: "a" * 19 + "o")
        self.assertIn("max_repeat_ratio", {c["name"] for c in r["rule_checks"] if not c["pass"]})
        r = tv.thick_validate(cfg, 1.0, 1.1, lambda p, s, n: "x" * 30 + "ok")
        self.assertIn("max_length", {c["name"] for c in r["rule_checks"] if not c["pass"]})

    # {"責務":{"test_gap_limit":"差が上限を超えたら不合格にする"},"引数":[],"戻り値":[]}
    def test_gap_limit(self):
        cfg = {"prompts": ["a"], "max_gap": 0.3}
        self.assertTrue(tv.thick_validate(cfg, 1.0, 1.2, fake_generate)["pass"])
        r = tv.thick_validate(cfg, 1.0, 1.5, fake_generate)
        self.assertFalse(r["pass"])
        self.assertEqual(len(r["reasons"]), 1)

    # {"責務":{"test_invalid_config":"不正な設定を拒否する"},"引数":[],"戻り値":[]}
    def test_invalid_config(self):
        bads = [None, [], {}, {"prompts": []}, {"prompts": [""]}, {"prompts": "a"}, {"prompts": ["a"], "x": 1},
                {"prompts": ["a"], "max_new_tokens": 0}, {"prompts": ["a"], "max_new_tokens": True},
                {"prompts": ["a"], "seed": 1.5}, {"prompts": ["a"], "max_gap": 0},
                {"prompts": ["a"], "max_gap": float("nan")}, {"prompts": ["a"], "rules": []},
                {"prompts": ["a"], "rules": {"zzz": 1}}, {"prompts": ["a"], "rules": {"min_length": -1}},
                {"prompts": ["a"], "rules": {"min_length": 5, "max_length": 2}},
                {"prompts": ["a"], "rules": {"max_repeat_ratio": 2}},
                {"prompts": ["a"], "rules": {"required_substrings": [""]}}]
        for b in bads:
            with self.subTest(b=b):
                with self.assertRaises(trainer.InputError):
                    tv.check_config(b)

    # {"責務":{"test_checkpoint_hook":"thick を渡した時だけ報告が出て、不合格は警告になり、既定では何も起きない"},"引数":[],"戻り値":[]}
    def test_checkpoint_hook(self):
        torch.manual_seed(0)
        model = torch.nn.Linear(2, 2)
        opt = torch.optim.SGD(model.parameters(), lr=0.1)
        cfg = {"prompts": ["a"], "rules": {"forbidden_substrings": ["ok"]}}
        calls = []

        # {"責務":{"thick":"試験用の分厚い検証"},"引数":{"step":"反復","valid":"検証の損失"},"戻り値":"報告"}
        def thick(step, valid):
            calls.append(step)
            return tv.thick_validate(cfg, 1.0, valid, fake_generate)

        for use in (False, True):
            with tempfile.TemporaryDirectory() as d:
                warnings, events = [], []
                with mock.patch.object(trainer, "emit", lambda k, p=None: events.append(k)):
                    ok = trainer.save_periodic_checkpoint(d, str(Path(d) / "checkpoint.pt"), CFG, {}, warnings, model, opt, 2,
                                                          [{"loss": 1.0}], torch.Generator(), "sig", {},
                                                          valid_loss=1.2, thick=thick if use else None)
                self.assertTrue(ok)
                self.assertEqual("thick_validation" in events, use)
                self.assertEqual(any("分厚い検証" in w for w in warnings), use)
        self.assertEqual(calls, [2])


if __name__ == "__main__":
    unittest.main()
