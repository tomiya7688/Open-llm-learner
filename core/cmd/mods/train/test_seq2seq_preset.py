# 用途プリセットを系列→系列の学習に接続する試験（U664）。
# {"責務":{"module":"seq2seq_train の preset 入力（既定の差し替え・未知名の拒否・無指定の従来動作）を確かめる"}}
import json
import os
import tempfile
import unittest

import seq2seq


# {"責務":{"_data"},"引数":{"tmp":"作業フォルダ"},"戻り値":"小さな対の JSONL のパス","副作用":"ファイルを書く"}
def _data(tmp):
    path = os.path.join(tmp, "pairs.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        for s, t in [("abc", "cba"), ("bca", "acb")]:
            f.write(json.dumps({"input": s, "output": t}) + "\n")
    return path


# {"責務":{"_config"},"引数":{"out":"成果物のフォルダ"},"戻り値":"config.json の辞書"}
def _config(out):
    with open(os.path.join(out, "config.json"), encoding="utf-8") as f:
        return json.load(f)


class Seq2SeqPresetTest(unittest.TestCase):
    # {"責務":{"test_translate_sets_d_model":"translate で d_model 128 になり、明示値が優先され、無視した名前が返ることを確かめる"}}
    def test_translate_sets_d_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "m")
            res = seq2seq.seq2seq_train({"dataset": _data(tmp), "out_dir": out, "preset": "translate", "epochs": 1})
            cfg = _config(out)
            self.assertEqual((cfg["d_model"], cfg["n_head"], cfg["n_layer"]), (128, 4, 2))
            self.assertEqual(res["preset_ignored"], ["arch", "context", "steps"])
            out2 = os.path.join(tmp, "m2")
            seq2seq.seq2seq_train({"dataset": _data(tmp), "out_dir": out2, "preset": "translate", "epochs": 1, "d_model": 64})
            self.assertEqual(_config(out2)["d_model"], 64)

    # {"責務":{"test_unknown_preset_rejected":"未知・文字列でない preset を ValueError で拒否することを確かめる"}}
    def test_unknown_preset_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            for bad in ("nope", 3, None):
                with self.assertRaises(ValueError):
                    seq2seq.seq2seq_train({"dataset": _data(tmp), "out_dir": os.path.join(tmp, "m"), "preset": bad})

    # {"責務":{"test_without_preset_unchanged":"preset 無しは従来の既定（d_model 32）で動き、preset_ignored を返さないことを確かめる"}}
    def test_without_preset_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "m")
            res = seq2seq.seq2seq_train({"dataset": _data(tmp), "out_dir": out, "epochs": 1})
            self.assertEqual(_config(out)["d_model"], 32)
            self.assertNotIn("preset_ignored", res)


if __name__ == "__main__":
    unittest.main()
