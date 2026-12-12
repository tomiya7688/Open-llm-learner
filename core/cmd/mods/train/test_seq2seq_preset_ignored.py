# 系列→系列の preset_ignored の試験（U675）。translate・proofread・annotate で、無視した設定名の一覧が期待どおりになることを確かめる。
# {"責務":{"module":"seq2seq_train の preset_ignored が、translate・proofread・annotate の三件で期待どおりの一覧になり、使われた設定は無視されないことを確かめる"},
#  "処理":["三つの preset で小さな学習を 1 エポック回す","preset_ignored が [arch, context, steps] になることを確かめる","config.json に preset の d_model・n_head・n_layer が入ることを確かめる","preset 無しでは preset_ignored を返さないことを確かめる"],
#  "補足":"既存の seq2seq の振る舞いは変えない。試験のみを追加する（U664 の試験は test_seq2seq_preset.py）"}
import json
import os
import tempfile
import unittest

import seq2seq

# 三つの preset の、seq2seq が使う設定の期待値（d_model・n_head・n_layer）と、無視される名前の期待値
EXPECTED = {
    "translate": {"d_model": 128, "n_head": 4, "n_layer": 2},
    "proofread": {"d_model": 96, "n_head": 4, "n_layer": 2},
    "annotate": {"d_model": 128, "n_head": 4, "n_layer": 3},
}
IGNORED = ["arch", "context", "steps"]


# {"責務":{"_data":"小さな系列→系列の対の JSONL を作る"},
#  "引数":{"tmp":"作業フォルダ"},"戻り値":"JSONL のパス","副作用":"ファイルを書く"}
def _data(tmp):
    path = os.path.join(tmp, "pairs.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        for s, t in [("abc", "cba"), ("bca", "acb")]:
            f.write(json.dumps({"input": s, "output": t}) + "\n")
    return path


# {"責務":{"_config":"成果物の config.json を読む"},
#  "引数":{"out":"成果物のフォルダ"},"戻り値":"config.json の辞書"}
def _config(out):
    with open(os.path.join(out, "config.json"), encoding="utf-8") as f:
        return json.load(f)


class Seq2SeqPresetIgnoredTest(unittest.TestCase):
    # {"責務":{"Seq2SeqPresetIgnoredTest":"系列→系列の preset_ignored の一覧を確かめる"}}

    def test_each_preset_ignores_arch_context_steps(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, used in EXPECTED.items():
                with self.subTest(preset=name):
                    out = os.path.join(tmp, name)
                    res = seq2seq.seq2seq_train({"dataset": _data(tmp), "out_dir": out,
                                                 "preset": name, "epochs": 1})
                    self.assertEqual(res["preset_ignored"], IGNORED)
                    cfg = _config(out)
                    self.assertEqual({k: cfg[k] for k in used}, used)

    def test_ignored_list_never_has_used_names(self):
        # 使う名前（d_model・n_head・n_layer・batch_size）は無視の一覧に入らない
        for name in EXPECTED:
            with self.subTest(preset=name):
                _, ignored = seq2seq._preset_defaults(name)
                self.assertEqual(ignored, IGNORED)
                for used in ("d_model", "n_head", "n_layer", "batch_size"):
                    self.assertNotIn(used, ignored)

    def test_without_preset_there_is_no_preset_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "m")
            res = seq2seq.seq2seq_train({"dataset": _data(tmp), "out_dir": out, "epochs": 1})
            self.assertNotIn("preset_ignored", res)


if __name__ == "__main__":
    unittest.main()
