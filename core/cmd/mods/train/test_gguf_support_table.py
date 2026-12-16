#!/usr/bin/env python3
# GGUF の構造の対応表と、書き出しの入口での拒否を確かめる試験（V4105）。
# {"責務":{"GgufSupportTableTest":"表の内容・判定・未知の構造・export_gguf の拒否を確かめる"},"副作用":{"ファイル":"一時フォルダ"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gguf_support_table as table  # noqa: E402
import trainer  # noqa: E402


class GgufSupportTableTest(unittest.TestCase):
    def test_table_shape(self):
        # {"責務":{"test_table_shape":"指定の五構造が表にあり、値の形が正しい"}}
        for name in ("transformer", "gru", "lstm", "hybrid", "moe"):
            self.assertIn(name, table.SUPPORTED)
        for name, e in table.SUPPORTED.items():
            self.assertIsInstance(e["writable"], bool, name)
            self.assertTrue(e["reason"], name)

    def test_only_llama_writable(self):
        # {"責務":{"test_only_llama_writable":"書けるのは writer が写せる llama だけで、hybrid・moe を含む他は不可（理由は日本語）"}}
        self.assertEqual(table.check_writable("llama"), {"ok": True})
        for name in ("transformer", "gru", "lstm", "hybrid", "moe"):
            r = table.check_writable(name)
            self.assertFalse(r["ok"], name)
            self.assertTrue(any(ord(c) > 0x3000 for c in r["reason"]), name)

    def test_unknown_raises(self):
        # {"責務":{"test_unknown_raises":"未知の構造名・空・非文字列は ValueError"}}
        for bad in ("cnn", "", None, 3):
            with self.assertRaises(ValueError):
                table.check_writable(bad)

    def test_export_refuses_before_writing(self):
        # {"責務":{"test_export_refuses_before_writing":"書けない構造・未知の構造は InputError で、ファイルを作らず model.pt も読まない"}}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for arch in ("hybrid", "moe", "gru", "cnn"):
                with self.subTest(arch=arch):
                    m = root / arch
                    m.mkdir()
                    (m / "config.json").write_text(json.dumps({"arch": arch}), encoding="utf-8")
                    (m / "model.pt").write_bytes(b"")
                    out = root / f"{arch}.gguf"
                    with self.assertRaises(trainer.InputError) as cm:
                        trainer.export_gguf({"model_dir": str(m), "out_path": str(out)})
                    self.assertIn("GGUF の書き出し", str(cm.exception))
                    if arch in table.SUPPORTED:
                        self.assertIn(table.SUPPORTED[arch]["reason"], str(cm.exception))
                    self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
