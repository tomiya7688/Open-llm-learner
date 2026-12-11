#!/usr/bin/env python3
# 用途プリセット character・calc・lora-base（U456）と、calc のデータ生成・評価（U457）の試験。
# {"責務":{"module":"追加プリセットの検査通過、土台の学習後に LoRA で口調を足す往復、calc の決定的な生成と完全一致率の評価を確かめる"},
#  "副作用":{"ファイル":"一時フォルダに書く"}}
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calc_data  # noqa: E402
import presets  # noqa: E402
import trainer  # noqa: E402

SMALL = {"d_model": 16, "n_layer": 1, "n_head": 2, "context": 8, "batch_size": 4, "steps": 30,
         "device": "cpu", "seed": 0, "lr": 0.01}


# {"責務":{"PresetAdditionTest":"追加した三つのプリセットが検査を通り、既定の値を持つことを確かめる"}}
class PresetAdditionTest(unittest.TestCase):
    # {"責務":{"test_new_presets_pass_trainer_settings":"character・calc・lora-base が全ての規則で trainer.settings を通る"}}
    def test_new_presets_pass_trainer_settings(self):
        for pid in ("character", "calc", "lora-base"):
            for r in presets.RULES:
                with self.subTest(preset=pid, rule=r["id"]):
                    res = presets.preset_apply({"preset": pid, "rule": r["id"]})
                    cfg = trainer.settings({"recipe": res["recipe"]})
                    self.assertEqual(cfg["arch"], "transformer")

    # {"責務":{"test_lora_base_defaults":"lora-base は lora_rank と全層の対象を既定に持ち、calc は短い文脈とバイト語彙"}}
    def test_lora_base_defaults(self):
        cfg = trainer.settings({"recipe": presets.preset_apply({"preset": "lora-base"})["recipe"]})
        self.assertGreater(cfg["lora_rank"], 0)
        self.assertEqual(cfg["lora_target"], "all")
        calc = trainer.settings({"recipe": presets.preset_apply({"preset": "calc"})["recipe"]})
        self.assertLessEqual(calc["context"], 32)
        self.assertEqual(calc["vocab_merges"], 0)


# {"責務":{"LoraRoundtripTest":"lora-base で土台を学習し、LoRA で口調を足す往復を小さな学習で確かめる"}}
class LoraRoundtripTest(unittest.TestCase):
    # {"責務":{"test_base_then_lora_tone":"土台（lora_rank 0）を学習し、同じプリセットの LoRA 設定で口調のデータを学習すると、基の重みは変わらず LoRA 分だけ変わる"}}
    def test_base_then_lora_tone(self):
        import torch
        with tempfile.TemporaryDirectory() as root:
            Path(root, "base.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            Path(root, "tone.txt").write_text("the cat sat on the mat, nya! " * 40, encoding="utf-8")
            base_recipe = presets.preset_apply({"preset": "lora-base", "overrides": dict(SMALL, lora_rank=0)})["recipe"]
            base_out = os.path.join(root, "base")
            trainer.train({"recipe": base_recipe, "dataset": os.path.join(root, "base.txt"), "out_dir": base_out,
                           "skip_hardware_check": True})
            lora_recipe = presets.preset_apply({"preset": "lora-base", "overrides": dict(SMALL, lora_rank=2)})["recipe"]
            self.assertEqual(lora_recipe["settings"]["lora_target"], "all")
            tone_out = os.path.join(root, "tone")
            trainer.train({"recipe": lora_recipe, "dataset": os.path.join(root, "tone.txt"), "out_dir": tone_out,
                           "init_model_dir": base_out, "skip_hardware_check": True})
            a = torch.load(os.path.join(base_out, "model.pt"), weights_only=False)
            b = torch.load(os.path.join(tone_out, "model.pt"), weights_only=False)
            self.assertEqual(a.keys(), b.keys())  # 補正は足し込まれ、成果物の形は土台と同じ
            self.assertTrue(any(not torch.allclose(a[k].float(), b[k].float()) for k in a))
            with open(os.path.join(tone_out, "config.json"), encoding="utf-8") as f:
                self.assertEqual(json.load(f)["lora_rank"], 2)
            # 口調のデータでの損失は、土台より下がる
            tone = os.path.join(root, "tone.txt")
            before = trainer.evaluate({"model_dir": base_out, "dataset": tone, "device": "cpu"})["loss"]
            after = trainer.evaluate({"model_dir": tone_out, "dataset": tone, "device": "cpu"})["loss"]
            self.assertLess(after, before)


# {"責務":{"CalcDataTest":"calc のデータ生成の決定性・形式・桁数と、完全一致率の評価を確かめる"}}
class CalcDataTest(unittest.TestCase):
    # {"責務":{"test_items_are_deterministic_and_correct":"同じ seed は同じ一覧で、答えが式の計算と一致し、桁数の上限を守る"}}
    def test_items_are_deterministic_and_correct(self):
        req = {"seed": 3, "count": 300, "max_digits": 2}
        a, b = calc_data.calc_items(req)["items"], calc_data.calc_items(req)["items"]
        self.assertEqual(a, b)
        self.assertNotEqual(a, calc_data.calc_items(dict(req, seed=4))["items"])
        ops_seen = set()
        for it in a:
            expr = it["prompt"][:-1]
            self.assertTrue(it["prompt"].endswith("="))
            op = next(c for c in "+-*/" if c in expr)
            ops_seen.add(op)
            x, y = expr.split(op)
            x, y = int(x), int(y)
            want = {"+": x + y, "-": x - y, "*": x * y, "/": x // y if y else None}[op]
            self.assertEqual(str(want), it["answer"])
            self.assertGreaterEqual(want, 0)
            if op in "+-*":
                self.assertLessEqual(len(str(x)), 2)
                self.assertLessEqual(len(str(y)), 2)
            else:
                self.assertEqual(x % y, 0)
        self.assertEqual(ops_seen, set("+-*/"))

    # {"責務":{"test_generate_writes_folder_format":"フォルダ形式（.txt、1 行 1 式）で書き、同じ seed なら同じ内容"}}
    def test_generate_writes_folder_format(self):
        with tempfile.TemporaryDirectory() as root:
            r1 = calc_data.calc_generate({"seed": 1, "count": 450, "out_dir": os.path.join(root, "a")})
            r2 = calc_data.calc_generate({"seed": 1, "count": 450, "out_dir": os.path.join(root, "b")})
            self.assertEqual((r1["files"], r1["count"]), (3, 450))
            names = sorted(os.listdir(os.path.join(root, "a")))
            self.assertEqual(names, ["calc-0000.txt", "calc-0001.txt", "calc-0002.txt"])
            for n in names:
                self.assertEqual(Path(root, "a", n).read_bytes(), Path(root, "b", n).read_bytes())
            lines = Path(root, "a", names[0]).read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 200)
            self.assertRegex(lines[0], r"^\d+[-+*/]\d+=\d+$")
            self.assertEqual(r2["files"], 3)

    # {"責務":{"test_bad_requests_are_refused":"桁数・件数・演算子・出力先の誤りを拒否する"}}
    def test_bad_requests_are_refused(self):
        for bad in ({"max_digits": 0}, {"max_digits": 7}, {"count": 0}, {"seed": -1}, {"ops": ""}, {"ops": "%"},
                    {"ops": "++"}, {"count": True}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                calc_data.calc_items(bad)
        with self.assertRaises(ValueError):
            calc_data.calc_generate({"count": 1})

    # {"責務":{"test_exact_match_rate_core":"答えの取り出しと完全一致率（外れの記録を含む）を、モデル無しで確かめる"}}
    def test_exact_match_rate_core(self):
        self.assertEqual(calc_data.extract_answer("46\nx"), "46")
        self.assertEqual(calc_data.extract_answer("abc"), "")
        items = [{"prompt": "1+1=", "answer": "2"}, {"prompt": "2+2=", "answer": "4"}]
        r = calc_data.exact_match_rate(items, lambda p: {"1+1=": "2\n", "2+2=": "5\n"}[p])
        self.assertEqual((r["correct"], r["total"], r["exact_match"]), (1, 2, 0.5))
        self.assertEqual(r["misses"], [{"prompt": "2+2=", "answer": "4", "got": "5"}])
        with self.assertRaises(ValueError):
            calc_data.exact_match_rate([], lambda p: "")

    # {"責務":{"test_trained_model_evaluation_runs":"calc プリセットで小さく学習した成果物を評価でき、率が 0〜1 で決定的"}}
    def test_trained_model_evaluation_runs(self):
        with tempfile.TemporaryDirectory() as root:
            data = os.path.join(root, "data")
            calc_data.calc_generate({"seed": 1, "count": 400, "max_digits": 1, "ops": "+", "out_dir": data})
            recipe = presets.preset_apply({"preset": "calc", "rule": "rule-quick",
                                           "overrides": {"d_model": 32, "steps": 60, "device": "cpu", "context": 16}})["recipe"]
            out = os.path.join(root, "m")
            trainer.train({"recipe": recipe, "dataset": data, "out_dir": out, "skip_hardware_check": True})
            req = {"model_dir": out, "seed": 99, "count": 20, "max_digits": 1, "ops": "+", "device": "cpu"}
            r1, r2 = calc_data.calc_exact_match(req), calc_data.calc_exact_match(req)
            self.assertEqual(r1, r2)
            self.assertEqual(r1["total"], 20)
            self.assertTrue(0.0 <= r1["exact_match"] <= 1.0)


if __name__ == "__main__":
    unittest.main()
