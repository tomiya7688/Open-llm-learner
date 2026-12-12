# 系列→系列の生成の長さ上限の試験（U669）。
# {"責務":{"module":"長すぎる入力や上限外の指定が、IndexError ではなく ValueError で拒否されることを確かめる"}}
import json
import os
import shutil
import tempfile
import unittest

import seq2seq

PAIRS = [("abc", "cba"), ("aab", "baa"), ("bca", "acb"), ("cab", "bac")]


# {"責務":{"Seq2SeqLimitsTest":"入力と出力の長さの上限を確かめる試験群"}}
class Seq2SeqLimitsTest(unittest.TestCase):
    # {"責務":{"setUpClass":"小さな設定で一度だけ学習する"},"副作用":"一時フォルダに成果物を書く"}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        data = os.path.join(cls.tmp, "pairs.jsonl")
        with open(data, "w", encoding="utf-8") as f:
            for s, t in PAIRS * 3:
                f.write(json.dumps({"input": s, "output": t}) + "\n")
        cls.good = os.path.join(cls.tmp, "good")
        seq2seq.seq2seq_train({"dataset": data, "out_dir": cls.good, "epochs": 2, "lr": 0.01, "d_model": 16, "seed": 1})

    # {"責務":{"tearDownClass":"一時フォルダを消す"},"副作用":"一時フォルダを削除する"}
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # {"責務":{"test_too_long_input_is_value_error":"上限を 1 文字でも超える入力が ValueError になることを確かめる"}}
    def test_too_long_input_is_value_error(self):
        for n in (seq2seq.MAX_LEN + 1, seq2seq.MAX_LEN * 4):
            with self.assertRaises(ValueError):
                seq2seq.seq2seq_generate({"model_dir": self.good, "text": "a" * n})

    # {"責務":{"test_input_at_limit_works":"上限ちょうどの入力は拒否されず、出力も上限内であることを確かめる"}}
    def test_input_at_limit_works(self):
        out = seq2seq.seq2seq_generate({"model_dir": self.good, "text": "a" * seq2seq.MAX_LEN, "max_new_tokens": seq2seq.MAX_LEN})
        self.assertLess(len(out["text"]), seq2seq.MAX_LEN)

    # {"責務":{"test_max_new_tokens_over_limit":"出力の上限（MAX_LEN）を超える・範囲外の max_new_tokens が ValueError になることを確かめる"}}
    def test_max_new_tokens_over_limit(self):
        for n in (seq2seq.MAX_LEN + 1, 0, -1, True, 1.5, "8"):
            with self.assertRaises(ValueError, msg=repr(n)):
                seq2seq.seq2seq_generate({"model_dir": self.good, "text": "abc", "max_new_tokens": n})

    # {"責務":{"test_config_max_len_over_limit":"config の max_len を MAX_LEN より大きく書き換えても、IndexError にならず ValueError になることを確かめる"}}
    def test_config_max_len_over_limit(self):
        d = os.path.join(self.tmp, "tampered")
        shutil.copytree(self.good, d)
        path = os.path.join(d, "config.json")
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
        cfg["max_len"] = seq2seq.MAX_LEN * 4
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f)
        with self.assertRaises(ValueError):
            seq2seq.seq2seq_generate({"model_dir": d, "text": "a" * (seq2seq.MAX_LEN + 1)})

    # {"責務":{"test_read_pairs_over_limit":"学習データの入力・出力が上限を超える行が ValueError になることを確かめる"}}
    def test_read_pairs_over_limit(self):
        for row in ({"input": "a" * (seq2seq.MAX_LEN + 1), "output": "b"}, {"input": "a", "output": "b" * seq2seq.MAX_LEN}):
            path = os.path.join(self.tmp, "long.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            with self.assertRaises(ValueError):
                seq2seq.read_pairs(path)


if __name__ == "__main__":
    unittest.main()
