#!/usr/bin/env python3
# llama 以外の構造の GGUF 書き出しが、写せない理由つきで拒否されることを確かめる試験（U922）。
# {"責務":{"GgufArchRejectTest":"実際のテンソル名が llama の名前の表に写せないことと、拒否の入力を確かめる"},
#  "処理":["各 arch の小さなモデルを作り、重みの名前が llama の表を満たさないことを見る","config.json だけの成果物で拒否と理由を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

NON_LLAMA = ("transformer", "lstm", "gru", "hybrid", "moe", "ssm", "small_encoder")


# {"責務":{"small_cfg":"小さな設定を作る"},"引数":{"arch":"構造"},"戻り値":"config の辞書"}
def small_cfg(arch):
    return {"arch": arch, "d_model": 16, "n_layer": 2, "n_head": 2, "n_kv_head": 2, "context": 16, "vocab_merges": 8,
            "moe": {"experts": 4, "expert_hidden": 16, "top_k": 2}}


class GgufArchRejectTest(unittest.TestCase):
    def test_tensor_names_do_not_map_to_llama(self):
        # {"責務":{"test_tensor_names_do_not_map_to_llama":"llama 以外の arch の重みの名前では、llama の名前の表を満たせない（拒否の根拠）"}}
        need = {mine for mine, _ in trainer.llama_tensor_names(2)}
        for arch in NON_LLAMA:
            with self.subTest(arch=arch):
                names = set(trainer.make_model(small_cfg(arch)).state_dict())
                self.assertFalse(need <= names, f"{arch} が llama の名前を全て持つ。拒否の決定を見直す")

    def test_llama_names_are_complete(self):
        # {"責務":{"test_llama_names_are_complete":"llama は表の名前を全て持つ（対象の範囲の確認）"}}
        need = {mine for mine, _ in trainer.llama_tensor_names(2)}
        names = set(trainer.make_model(small_cfg("llama")).state_dict())
        self.assertTrue(need <= names)

    def test_reject_has_reason_and_no_file(self):
        # {"責務":{"test_reject_has_reason_and_no_file":"全ての対象外 arch が理由つきの InputError になり、ファイルを作らず、model.pt を読む前に拒否する"}}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for arch in NON_LLAMA:
                with self.subTest(arch=arch):
                    self.assertIn(arch, trainer.GGUF_UNSUPPORTED_ARCH)
                    model = root / f"m_{arch}"
                    model.mkdir()
                    (model / "config.json").write_text(json.dumps(small_cfg(arch)), encoding="utf-8")
                    (model / "model.pt").write_bytes(b"")  # 読まれたら別の誤りになる
                    out = root / f"{arch}.gguf"
                    with self.assertRaises(trainer.InputError) as cm:
                        trainer.export_gguf({"model_dir": str(model), "out_path": str(out)})
                    self.assertIn(trainer.GGUF_UNSUPPORTED_ARCH[arch], str(cm.exception))
                    self.assertFalse(out.exists())

    def test_missing_arch_rejected(self):
        # {"責務":{"test_missing_arch_rejected":"arch が無い config も拒否する"}}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "config.json").write_text("{}", encoding="utf-8")
            (root / "model.pt").write_bytes(b"")
            with self.assertRaises(trainer.InputError):
                trainer.export_gguf({"model_dir": str(root), "out_path": str(root / "o.gguf")})
            self.assertFalse((root / "o.gguf").exists())


if __name__ == "__main__":
    unittest.main()
