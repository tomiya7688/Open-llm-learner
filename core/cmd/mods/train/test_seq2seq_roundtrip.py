# 系列→系列の成果物の往復試験と、壊れた成果物の読込み拒否の試験。
# {"責務":{"module":"学習→保存→読込み→生成の往復と、成果物を壊した時の ValueError を小さな設定で確かめる"}}
import json
import os
import shutil
import tempfile
import unittest

import seq2seq

PAIRS = [("abc", "cba"), ("aab", "baa"), ("bca", "acb"), ("cab", "bac")]


# {"責務":{"Seq2SeqRoundtripTest":"成果物の往復と破損時の拒否を確かめる試験群"}}
class Seq2SeqRoundtripTest(unittest.TestCase):
    # {"責務":{"setUpClass":"小さな設定で一度だけ学習し、共有の成果物を作る"},"副作用":"一時フォルダに成果物を書く"}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        data = os.path.join(cls.tmp, "pairs.jsonl")
        with open(data, "w", encoding="utf-8") as f:
            for s, t in PAIRS * 3:
                f.write(json.dumps({"input": s, "output": t}) + "\n")
        cls.good = os.path.join(cls.tmp, "good")
        seq2seq.seq2seq_train({"dataset": data, "out_dir": cls.good, "epochs": 5, "lr": 0.01, "d_model": 16, "seed": 1})

    # {"責務":{"tearDownClass":"一時フォルダを消す"},"副作用":"一時フォルダを削除する"}
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # {"責務":{"_copy":"共有の成果物を別の場所へ複製して返す"},"戻り値":"複製先のフォルダ","副作用":"フォルダを作る"}
    def _copy(self, name):
        dst = os.path.join(self.tmp, name)
        shutil.copytree(self.good, dst)
        return dst

    # {"責務":{"_edit_config":"複製した成果物の config.json を書き換える"},"引数":{"d":"成果物のフォルダ","fn":"設定の辞書を直す関数"},"副作用":"config.json を書く"}
    def _edit_config(self, d, fn):
        path = os.path.join(d, "config.json")
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
        fn(cfg)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False)

    # {"責務":{"test_roundtrip_same_output":"複製した成果物でも、同じ入力に同じ出力が返ることを確かめる"}}
    def test_roundtrip_same_output(self):
        copy = self._copy("copy_ok")
        for text in ("abc", "bca", "a"):
            a = seq2seq.seq2seq_generate({"model_dir": self.good, "text": text, "max_new_tokens": 6})
            b = seq2seq.seq2seq_generate({"model_dir": copy, "text": text, "max_new_tokens": 6})
            self.assertEqual(a, b)
            self.assertIsInstance(a["text"], str)

    # {"責務":{"test_missing_vocab":"config.json の語彙が欠ける・壊れた時に ValueError にすることを確かめる"}}
    def test_missing_vocab(self):
        d = self._copy("no_chars")
        self._edit_config(d, lambda c: c.pop("chars"))
        with self.assertRaises(ValueError):
            seq2seq.load_seq2seq(d)
        with self.assertRaises(ValueError):
            seq2seq.seq2seq_generate({"model_dir": d, "text": "abc"})
        d2 = self._copy("short_chars")
        self._edit_config(d2, lambda c: c.update(chars=c["chars"][:-1]))
        with self.assertRaises(ValueError):
            seq2seq.load_seq2seq(d2)
        d3 = self._copy("bad_chars_type")
        self._edit_config(d3, lambda c: c.update(chars="abc"))
        with self.assertRaises(ValueError):
            seq2seq.load_seq2seq(d3)

    # {"責務":{"test_missing_files":"model.pt や config.json が無い・壊れている時に ValueError にすることを確かめる"}}
    def test_missing_files(self):
        d = self._copy("no_model")
        os.remove(os.path.join(d, "model.pt"))
        with self.assertRaises(ValueError):
            seq2seq.load_seq2seq(d)
        d2 = self._copy("no_config")
        os.remove(os.path.join(d2, "config.json"))
        with self.assertRaises(ValueError):
            seq2seq.load_seq2seq(d2)
        d3 = self._copy("broken_model")
        with open(os.path.join(d3, "model.pt"), "wb") as f:
            f.write(b"not a checkpoint")
        with self.assertRaises(ValueError):
            seq2seq.load_seq2seq(d3)
        d4 = self._copy("broken_json")
        with open(os.path.join(d4, "config.json"), "w", encoding="utf-8") as f:
            f.write("{")
        with self.assertRaises(ValueError):
            seq2seq.load_seq2seq(d4)

    # {"責務":{"test_wrong_version":"形式名・版が違う成果物を ValueError にすることを確かめる"}}
    def test_wrong_version(self):
        d = self._copy("bad_version")
        self._edit_config(d, lambda c: c.update(format_version="999"))
        with self.assertRaises(ValueError):
            seq2seq.load_seq2seq(d)
        d2 = self._copy("bad_format")
        self._edit_config(d2, lambda c: c.update(format="other"))
        with self.assertRaises(ValueError):
            seq2seq.load_seq2seq(d2)

    # {"責務":{"test_mismatched_config":"設定と重みが合わない（d_model 違い）成果物を ValueError にすることを確かめる"}}
    def test_mismatched_config(self):
        d = self._copy("bad_dim")
        self._edit_config(d, lambda c: c.update(d_model=24))
        with self.assertRaises(ValueError):
            seq2seq.load_seq2seq(d)


if __name__ == "__main__":
    unittest.main()
