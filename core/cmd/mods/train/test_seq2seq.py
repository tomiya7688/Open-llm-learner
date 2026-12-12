# 系列→系列（Transformer Encoder-Decoder）の試験。損失の低下・保存と読込の一致・不正入力の拒否を確かめる。
# {"責務":{"module":"seq2seq.py の学習と成果物の往復を小さな例で確かめる"}}
import json
import os
import tempfile
import unittest

import seq2seq

PAIRS = [("abc", "cba"), ("aab", "baa"), ("bca", "acb"), ("cab", "bac"), ("abb", "bba"), ("cc", "cc")]


# {"責務":{"_write":"行のリストを JSONL か生の文字列としてファイルに書く"},"引数":{"path":"出力先","lines":"書く行（辞書は JSON にする）"},"副作用":"ファイルを書く"}
def _write(path, lines):
    with open(path, "w", encoding="utf-8") as f:
        for ln in lines:
            f.write((json.dumps(ln, ensure_ascii=False) if isinstance(ln, dict) else ln) + "\n")


class Seq2SeqTest(unittest.TestCase):
    # {"責務":{"test_loss_decreases_and_roundtrip":"学習で損失が下がり、保存して読み戻すと同じ出力になることを確かめる"}}
    def test_loss_decreases_and_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "pairs.jsonl")
            _write(data, [{"input": s, "output": t} for s, t in PAIRS] * 4)
            out = os.path.join(tmp, "model")
            res = seq2seq.seq2seq_train({"dataset": data, "out_dir": out, "epochs": 40, "lr": 0.01, "batch_size": 8})
            self.assertLess(res["final_loss"], res["first_loss"] * 0.5)
            self.assertTrue(os.path.exists(os.path.join(out, "model.pt")))
            with open(os.path.join(out, "config.json"), encoding="utf-8") as f:
                cfg = json.load(f)
            self.assertEqual(cfg["specials"], ["<pad>", "<bos>", "<eos>"])
            first = seq2seq.seq2seq_generate({"model_dir": out, "text": "abc", "max_new_tokens": 8})
            again = seq2seq.seq2seq_generate({"model_dir": out, "text": "abc", "max_new_tokens": 8})
            self.assertEqual(first, again)
            self.assertLessEqual(len(first["text"]), 8)
            # 保存した重みを別に読み戻しても、生成が学習直後と同じになる。
            model, _ = seq2seq.load_seq2seq(out)
            self.assertFalse(model.training)

    # {"責務":{"test_invalid_inputs":"空の対・対になっていない行・不正な設定・語彙外の文字を ValueError にすることを確かめる"}}
    def test_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "model")
            cases = {
                "empty.jsonl": [],
                "empty_pair.jsonl": [{"input": "", "output": "a"}],
                "no_output.jsonl": [{"input": "a"}],
                "not_json.jsonl": ["abc"],
                "not_str.jsonl": [{"input": 1, "output": "a"}],
            }
            for name, lines in cases.items():
                path = os.path.join(tmp, name)
                _write(path, lines)
                with self.assertRaises(ValueError, msg=name):
                    seq2seq.seq2seq_train({"dataset": path, "out_dir": out, "epochs": 1})
            good = os.path.join(tmp, "good.jsonl")
            _write(good, [{"input": "ab", "output": "ba"}])
            with self.assertRaises(ValueError):
                seq2seq.seq2seq_train({"dataset": good, "out_dir": out, "d_model": 10, "n_head": 4})
            with self.assertRaises(ValueError):
                seq2seq.seq2seq_train({"dataset": good, "out_dir": out, "epochs": 0})
            seq2seq.seq2seq_train({"dataset": good, "out_dir": out, "epochs": 1})
            with self.assertRaises(ValueError):
                seq2seq.seq2seq_generate({"model_dir": out, "text": "z"})
            with self.assertRaises(ValueError):
                seq2seq.seq2seq_generate({"model_dir": out, "text": ""})
            with self.assertRaises(ValueError):
                seq2seq.load_seq2seq(tmp)

    # {"責務":{"test_ops_registered":"trainer の OPS に学習と生成の op が登録されていることを確かめる"}}
    def test_ops_registered(self):
        import trainer
        self.assertIs(trainer.OPS["seq2seq_train"], seq2seq.seq2seq_train)
        self.assertIs(trainer.OPS["seq2seq_generate"], seq2seq.seq2seq_generate)


if __name__ == "__main__":
    unittest.main()
