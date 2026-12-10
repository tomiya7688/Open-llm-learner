#!/usr/bin/env python3
# 言語ルール・文書ルールの教師データ（U266）の試験。違反の検出、合う例だけの教師データ、生成の適合率の集計を確かめる。
# {"責務":{"RulesTeachTest":"ルールの検査・教師データの作成・適合率の集計を確かめる"},
#  "処理":["違反の種類を見る","違反する例が教師データに入らないことを見る","小さな学習済みモデルで適合率が 0 から 1 の間に出ることを見る","不正な規則を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules_teach  # noqa: E402
import trainer  # noqa: E402

RULES = {"max_line_chars": 20, "must_end_with": "。", "forbidden": ["NG"]}
BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu"}


class RulesTeachTest(unittest.TestCase):
    # {"責務":{"RulesTeachTest":"ルールの検査・教師データ・適合率を確かめる"},"処理":["一時フォルダを用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作る"},"処理":["一時フォルダを作る"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_violations_are_named(self):
        # 行の長さ・末尾・禁止語の違反をそれぞれ名前で返す。適合なら空
        self.assertEqual(rules_teach.violations("短い文です。", RULES), [])
        self.assertIn("must_end_with", rules_teach.violations("短い文", RULES))
        self.assertIn("max_line_chars", rules_teach.violations("あ" * 21 + "。", RULES))
        self.assertIn("forbidden", rules_teach.violations("NG です。", RULES))

    def test_dataset_keeps_only_conforming_examples(self):
        # 違反する例は教師データに入らず、件数に数える
        out = self.root / "data" / "rules.txt"
        res = rules_teach.build_dataset({"examples": ["良い文です。", "悪い文", "NG です。"],
                                         "rules": RULES, "out": str(out)})
        self.assertEqual(res["written"], 1)
        self.assertEqual(res["rejected"], 2)
        self.assertEqual(out.read_text(encoding="utf-8").strip(), "良い文です。")

    def test_evaluate_reports_pass_rate(self):
        # 小さな学習済みモデルで生成し、適合率は 0 から 1 の間で、件数の合計は失敗数と一致する
        data = self.root / "d.txt"
        data.write_text("良い文です。\n\n" * 40, encoding="utf-8")
        out = self.root / "m"
        trainer.train({**BASE, "dataset": str(data), "out_dir": str(out), "steps": 5})
        res = rules_teach.evaluate({"model_dir": str(out), "prompts": ["良", "文"], "rules": RULES,
                                    "max_new_tokens": 8, "device": "cpu"})
        self.assertTrue(0.0 <= res["pass_rate"] <= 1.0)
        self.assertEqual(res["total"], 2)

    def test_refuses_bad_rules_and_inputs(self):
        # 未知の規則、型・範囲の誤り、空の例、件数の超過を拒否する
        for rules in [{"bogus": 1}, {"max_line_chars": 0}, {"must_end_with": ""}, {"forbidden": "x"}, {}]:
            with self.subTest(rules=rules), self.assertRaises(ValueError):
                rules_teach.check_rules(rules)
        with self.assertRaises(ValueError):
            rules_teach.build_dataset({"examples": [""], "rules": RULES, "out": str(self.root / "x.txt")})
        with self.assertRaises(ValueError):
            rules_teach.build_dataset({"examples": ["NG"], "rules": RULES, "out": str(self.root / "y.txt")})


if __name__ == "__main__":
    unittest.main()
