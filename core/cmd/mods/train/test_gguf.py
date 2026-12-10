#!/usr/bin/env python3
# GGUF（版 3）の書き出しを、公式の読み取り器（gguf パッケージ）で確かめる試験。
# {"責務":{"GgufTest":"書いた GGUF の名前・次元・値・項目を、読み取り器で元の重みと照らす"},
#  "処理":["小さな重みと項目を GGUF に書く","gguf の読み取り器で名前・次元・値・項目を読み、元と比べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

try:
    import gguf  # noqa: E402
except ImportError:  # 読み取り器が無い環境では、この試験を飛ばす
    gguf = None


class GgufTest(unittest.TestCase):
    # {"責務":{"GgufTest":"GGUF の書き出しと、読み取り器での読み戻しを確かめる"},
    #  "処理":["重みと項目を書き、読み取り器で読む","名前・次元（ggml の順）・値・項目を比べる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    @unittest.skipIf(gguf is None, "gguf パッケージが無いため飛ばす")
    def test_round_trip_with_reader(self):
        # 名前・次元（逆順）・値が元と一致し、項目（整数と文字列）も読める
        state = {"tok.weight": torch.arange(12, dtype=torch.float32).reshape(3, 4),
                 "head.bias": torch.tensor([0.5, -1.25])}
        meta = {"general.architecture": "open-llm-learner", "olm.vocab_size": 260, "olm.merges": "[[1,2]]"}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "m.gguf"
            trainer.write_gguf(str(path), state, meta)
            reader = gguf.GGUFReader(str(path))
            names = {t.name: t for t in reader.tensors}
            self.assertEqual(set(names), set(state))
            t = names["tok.weight"]
            self.assertEqual(list(t.shape), [4, 3])  # ggml は次元を逆にして持つ
            self.assertTrue((t.data.reshape(3, 4) == state["tok.weight"].numpy()).all())
            self.assertTrue((names["head.bias"].data == state["head.bias"].numpy()).all())
            fields = {k: reader.fields[k] for k in meta}
            self.assertEqual(int(fields["olm.vocab_size"].parts[-1][0]), 260)
            self.assertEqual(bytes(fields["olm.merges"].parts[-1]).decode("utf-8"), "[[1,2]]")

    def test_header_is_gguf_v3(self):
        # 先頭は GGUF、版は 3（読み取り器が無くても確かめられる）
        state = {"w": torch.zeros(2, 2)}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "h.gguf"
            trainer.write_gguf(str(path), state, {"general.architecture": "x"})
            head = path.read_bytes()[:8]
        self.assertEqual(head[:4], b"GGUF")
        self.assertEqual(int.from_bytes(head[4:8], "little"), 3)



class GgufArchRejectTest(unittest.TestCase):
    # {"責務":{"test_non_llama_arch_is_rejected":"llama.cpp に対応する構造が無い GRU・LSTM・Transformer 系の成果物を、書き出しで拒否することを確かめる"},
    #  "処理":["arch を変えた設定だけの成果物フォルダを作る","export_gguf が拒否し、GGUF を作らないことを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
    def test_non_llama_arch_is_rejected(self):
        import json
        for arch in ("gru", "lstm", "transformer"):
            with self.subTest(arch=arch), tempfile.TemporaryDirectory() as tmp:
                model_dir = Path(tmp) / "model"
                model_dir.mkdir()
                (model_dir / "config.json").write_text(json.dumps({"arch": arch}), encoding="utf-8")
                (model_dir / "model.pt").write_bytes(b"")
                out = Path(tmp) / "out.gguf"
                with self.assertRaises(Exception) as cm:
                    trainer.export_gguf({"model_dir": str(model_dir), "out_path": str(out)})
                self.assertIn("llama", str(cm.exception))
                self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
