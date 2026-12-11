# 語彙の縮小版（vocab_shrink.py・U532）の試験。正本の不変・語彙と重みの縮小・符号化の同一性・入力の拒否を確かめる。
# {"責務":{"VocabShrinkTest":"縮小版の作成、正本の不変、行の対応、拒否を確かめる"},"副作用":{"ファイル":"一時フォルダに書く"}}
import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402
import vocab_shrink  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8, "batch_size": 4,
        "lr": 0.01, "seed": 0, "device": "cpu", "steps": 3, "vocab_merges": 8}


# {"責務":{"_digest":"ファイルの sha256 を返す"},"引数":{"path":"ファイル"},"戻り値":{"sha256":"16 進の文字列"}}
def _digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class VocabShrinkTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダに学習データと正本を作る。評価文は学習文の一部だけ"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = self._tmp.name
        self.data = os.path.join(self.root, "data.txt")
        Path(self.data).write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        self.small = os.path.join(self.root, "small.txt")
        Path(self.small).write_text("the the the the", encoding="utf-8")
        self.src = os.path.join(self.root, "src")
        trainer.train(dict(BASE, dataset=self.data, out_dir=self.src))

    # {"責務":{"test_shrink_drops_rows_and_keeps_source":"語彙・重みが減り、正本の重みは変わらず、残した行は元の行と同じ"}}
    def test_shrink_drops_rows_and_keeps_source(self):
        before = {n: _digest(os.path.join(self.src, n)) for n in os.listdir(self.src)}
        dst = os.path.join(self.root, "dst")
        res = vocab_shrink.vocab_shrink({"model_dir": self.src, "out_dir": dst, "dataset": self.small})
        self.assertEqual(before, {n: _digest(os.path.join(self.src, n)) for n in os.listdir(self.src)})
        self.assertLess(res["vocab_after"], res["vocab_before"])
        self.assertLess(res["bytes_after"], res["bytes_before"])
        self.assertGreaterEqual(res["vocab_after"], 256)
        new = torch.load(os.path.join(dst, "model.pt"), weights_only=True)
        old = torch.load(os.path.join(self.src, "model.pt"), weights_only=True)
        self.assertEqual(new["tok.weight"].shape[0], res["vocab_after"])
        self.assertTrue(torch.equal(new["tok.weight"][:256], old["tok.weight"][:256]))
        cfg = json.loads(Path(dst, "config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["vocab_size"], res["vocab_after"])
        self.assertEqual(len(trainer.load_merges(dst, cfg)), cfg["vocab_merges"])
        self.assertTrue(os.path.isfile(os.path.join(dst, "vocab_shrink.json")))

    # {"責務":{"test_used_text_encodes_to_same_tokens":"評価文を縮小後の語彙で符号化し復号すると、元の文に戻る"}}
    def test_used_text_encodes_to_same_tokens(self):
        dst = os.path.join(self.root, "dst")
        vocab_shrink.vocab_shrink({"model_dir": self.src, "out_dir": dst, "dataset": self.small})
        cfg = json.loads(Path(dst, "config.json").read_text(encoding="utf-8"))
        merges = trainer.load_merges(dst, cfg)
        raw = torch.tensor(list(b"the the the the"), dtype=torch.long)
        ids = trainer.encode_bpe(raw, merges, "gpt2")
        self.assertEqual(trainer.decode_bpe(ids.tolist(), merges), b"the the the the")
        self.assertLess(int(ids.max()), cfg["vocab_size"])

    # {"責務":{"test_plan_keep_keeps_dependencies":"使う統合の材料になる統合は残り、番号が振り直される"}}
    def test_plan_keep_keeps_dependencies(self):
        merges = [[1, 2], [256, 3], [4, 5]]  # 257 は 256 を材料にする
        plan = vocab_shrink.plan_keep(merges, {257})
        self.assertEqual(plan["keep_ids"][256:], [256, 257])
        self.assertEqual(plan["merges"], [[1, 2], [256, 3]])
        plan = vocab_shrink.plan_keep(merges, {258})
        self.assertEqual(plan["merges"], [[4, 5]])
        self.assertEqual(plan["id_map"][258], 256)

    # {"責務":{"test_bad_input_is_refused":"同じ場所・バイト語彙・評価文なしは拒否される"}}
    def test_bad_input_is_refused(self):
        with self.assertRaises(ValueError):
            vocab_shrink.vocab_shrink({"model_dir": self.src, "out_dir": self.src, "dataset": self.small})
        with self.assertRaises(ValueError):
            vocab_shrink.vocab_shrink({"model_dir": self.src, "out_dir": os.path.join(self.root, "x"),
                                       "dataset": os.path.join(self.root, "none.txt")})
        byte_dir = os.path.join(self.root, "byte")
        trainer.train(dict(BASE, vocab_merges=0, dataset=self.data, out_dir=byte_dir))
        with self.assertRaises(ValueError):
            vocab_shrink.vocab_shrink({"model_dir": byte_dir, "out_dir": os.path.join(self.root, "y"), "dataset": self.small})


if __name__ == "__main__":
    unittest.main()
