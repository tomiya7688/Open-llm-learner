# 外部アプリ向けの書き出しの試験（U716）。GGUF の生成は差し替え、配置と Modelfile の中身を確かめる。
# {"責務":{"test_runtime_export":"ollama の Modelfile・lm_studio の配置・拒否の理由を確かめる"},
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダを使う"}
import json
import os
import tempfile
import unittest
from unittest import mock

import runtime_export
import trainer


def fake_gguf(model_dir, out_path):
    with open(out_path, "wb") as f:
        f.write(b"GGUF")
    return {"out_path": out_path}


class RuntimeExportTest(unittest.TestCase):
    # {"責務":{"RuntimeExportTest":"runtime_export の試験"},"引数":{},"戻り値":{},"副作用":{}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.model = os.path.join(self.tmp.name, "my model")
        os.makedirs(self.model)
        with open(os.path.join(self.model, "config.json"), "w", encoding="utf-8") as f:
            json.dump({"arch": "llama", "context": 128}, f)
        self.out = os.path.join(self.tmp.name, "out")

    def tearDown(self):
        self.tmp.cleanup()

    def test_ollama_modelfile(self):
        with mock.patch.object(runtime_export, "_write_gguf", fake_gguf):
            res = trainer.OPS["runtime_export"]({"target": "ollama", "model_dir": self.model, "out_dir": self.out})
        with open(res["modelfile"], encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "FROM ./model.gguf")
        self.assertIn("PARAMETER num_ctx 128", lines)
        self.assertTrue(any(l.startswith("TEMPLATE ") for l in lines))
        self.assertTrue(os.path.isfile(os.path.join(self.out, "model.gguf")))

    def test_existing_gguf_is_used(self):
        with open(os.path.join(self.model, "x.gguf"), "wb") as f:
            f.write(b"GGUFX")
        res = runtime_export.runtime_export({"target": "ollama", "model_dir": self.model, "out_dir": self.out})
        with open(res["gguf"], "rb") as f:
            self.assertEqual(f.read(), b"GGUFX")

    def test_lm_studio_layout(self):
        with mock.patch.object(runtime_export, "_write_gguf", fake_gguf):
            res = runtime_export.runtime_export({"target": "lm_studio", "model_dir": self.model, "out_dir": self.out})
        expected = os.path.join(self.out, "open-llm-learner", "my-model", "my-model.gguf")
        self.assertEqual(res["gguf"], expected)
        self.assertTrue(os.path.isfile(expected))

    def test_unknown_target_rejected(self):
        with self.assertRaisesRegex(ValueError, "target"):
            runtime_export.runtime_export({"target": "x", "model_dir": self.model, "out_dir": self.out})

    def test_missing_model_dir_rejected(self):
        with self.assertRaisesRegex(ValueError, "model_dir"):
            runtime_export.runtime_export({"target": "ollama", "model_dir": os.path.join(self.tmp.name, "none"), "out_dir": self.out})

    def test_ungguffable_model_rejected_with_reason(self):
        def refuse(model_dir, out_path):
            raise ValueError("arch が llama ではありません")
        with mock.patch.object(runtime_export, "_write_gguf", refuse):
            with self.assertRaisesRegex(ValueError, "拒否します.*arch"):
                runtime_export.runtime_export({"target": "ollama", "model_dir": self.model, "out_dir": self.out})


if __name__ == "__main__":
    unittest.main()
