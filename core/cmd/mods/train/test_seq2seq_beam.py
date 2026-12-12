# 系列→系列のビーム探索の試験（U731）。
# {"責務":{"module":"beam の範囲検査、beam=1 が貪欲法と同じ結果、長さ上限、決定性を確かめる"}}
import json
import os
import shutil
import tempfile
import unittest

import seq2seq

PAIRS = [("abc", "cba"), ("aab", "baa"), ("bca", "acb"), ("cab", "bac")]


# {"責務":{"Seq2SeqBeamTest":"ビーム探索の試験群"}}
class Seq2SeqBeamTest(unittest.TestCase):
    # {"責務":{"setUpClass":"小さな設定で一度だけ学習する"},"副作用":"一時フォルダに成果物を書く"}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        data = os.path.join(cls.tmp, "pairs.jsonl")
        with open(data, "w", encoding="utf-8") as f:
            for s, t in PAIRS * 3:
                f.write(json.dumps({"input": s, "output": t}) + "\n")
        cls.good = os.path.join(cls.tmp, "good")
        seq2seq.seq2seq_train({"dataset": data, "out_dir": cls.good, "epochs": 20, "lr": 0.01, "d_model": 16, "seed": 1})

    # {"責務":{"tearDownClass":"一時フォルダを消す"},"副作用":"一時フォルダを削除する"}
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # {"責務":{"_gen":"成果物に対して生成を呼ぶ"},"引数":{"kw":"追加の引数"},"戻り値":"生成した文字列"}
    def _gen(self, text="abc", **kw):
        return seq2seq.seq2seq_generate(dict({"model_dir": self.good, "text": text}, **kw))["text"]

    # {"責務":{"test_beam_1_equals_default":"beam=1 が指定なし（貪欲法）と同じ出力になることを確かめる"}}
    def test_beam_1_equals_default(self):
        for t in ("abc", "bca", "cab"):
            self.assertEqual(self._gen(t), self._gen(t, beam=1))

    # {"責務":{"test_beam_range":"範囲外・整数でない beam が ValueError になることを確かめる"}}
    def test_beam_range(self):
        for b in (0, -1, 9, 1.5, "2", True, None):
            with self.subTest(beam=b), self.assertRaises(ValueError):
                self._gen(beam=b)
        for b in (1, 8):
            self.assertIsInstance(self._gen(beam=b), str)

    # {"責務":{"test_beam_respects_max_len":"beam>1 でも出力が上限長を超えないことを確かめる"}}
    def test_beam_respects_max_len(self):
        for b in (2, 4, 8):
            self.assertLessEqual(len(self._gen(beam=b, max_new_tokens=seq2seq.MAX_LEN)), seq2seq.MAX_LEN - 1)
            self.assertLessEqual(len(self._gen(beam=b, max_new_tokens=2)), 2)

    # {"責務":{"test_beam_deterministic":"同じ入力・同じ成果物（同じ seed で学習）で結果が繰り返し同じになることを確かめる"}}
    def test_beam_deterministic(self):
        self.assertEqual(self._gen(beam=4), self._gen(beam=4))
        data = os.path.join(self.tmp, "pairs.jsonl")
        other = os.path.join(self.tmp, "again")
        seq2seq.seq2seq_train({"dataset": data, "out_dir": other, "epochs": 20, "lr": 0.01, "d_model": 16, "seed": 1})
        a = seq2seq.seq2seq_generate({"model_dir": other, "text": "abc", "beam": 4})["text"]
        self.assertEqual(a, self._gen(beam=4))


if __name__ == "__main__":
    unittest.main()
