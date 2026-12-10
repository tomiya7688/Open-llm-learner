#!/usr/bin/env python3
# 生成の出力に補正層を通す（U291）の試験。規則が続きに効き、規則が不正なら拒否することを確かめる。
# {"責務":{"GeneratePostprocessTest":"生成の要求に postprocess を付けると続きが補正され、不正な規則は拒否されることを確かめる"},
#  "処理":["小さなモデルを学習する","postprocess の空白の規則で続きが整うことを見る","不正な規則を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu"}


class GeneratePostprocessTest(unittest.TestCase):
    # {"責務":{"GeneratePostprocessTest":"生成の補正を確かめる"},"処理":["一時フォルダに学習済みの成果物を作る"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと成果物を作る"},"処理":["テキストを書いて学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
        self.model = self.root / "m"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.model), "steps": 5})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_postprocess_applies_to_continuation(self):
        # 補正の規則を付けると、続きの行末の空白が取られる（本文は補正後の文字列と一致する）
        res = trainer.generate({"model_dir": str(self.model), "prompt": "the", "max_new_tokens": 20,
                                "device": "cpu", "postprocess": {"trim_lines": True}})
        self.assertEqual(res["continuation"], "\n".join(line.rstrip() for line in res["continuation"].split("\n")))
        self.assertTrue(res["text"].endswith(res["continuation"]))

    def test_bad_rules_are_refused(self):
        # 補正の規則が不正なら拒否する
        with self.assertRaises(ValueError):
            trainer.generate({"model_dir": str(self.model), "prompt": "the", "max_new_tokens": 4,
                              "device": "cpu", "postprocess": {"bogus": 1}})


if __name__ == "__main__":
    unittest.main()
