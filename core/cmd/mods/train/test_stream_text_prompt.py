#!/usr/bin/env python3
# HF 語彙の成果物で、文字列の prompt を stream で扱う試験（U313）。stream の結果と generate の結果が一致することを確かめる。
# {"責務":{"StreamTextPromptTest":"stream の本文が generate の続き（continuation）と同じになること"},
#  "処理":["U312 と同じ HF 語彙の成果物を作る","generate と stream で同じ prompt・温度 0 で生成する","本文が一致することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402
import test_text_prompt_ids as base  # noqa: E402


class StreamTextPromptTest(base.TextPromptIdsTest):
    def test_stream_text_matches_generate(self):
        # {"責務":{"test_stream_text_matches_generate":"stream の本文と generate の続きが一致する"}}
        req = {"model_dir": str(self.dir), "prompt": "abc", "max_new_tokens": 4, "temperature": 0, "device": "cpu"}
        gen = trainer.generate(dict(req))
        events = []
        with mock.patch.object(trainer, "emit", side_effect=lambda kind, data: events.append((kind, data))):
            res = trainer.runtime_generate_stream(dict(req))
        self.assertEqual(res["text"], gen["continuation"])
        self.assertTrue(all(kind == "token" for kind, _ in events))
        self.assertEqual("".join(d["text"] for _, d in events), res["text"])


if __name__ == "__main__":
    unittest.main()
