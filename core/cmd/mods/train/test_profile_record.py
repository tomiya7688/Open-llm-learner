#!/usr/bin/env python3
# 計測の記録（profile.json、U303）を確かめる試験。
# {"責務":{"ProfileRecordTest":"record を付けた計測で profile.json が成果物に残り、形式と計測の項目が揃うこと"},
#  "処理":["小さい Transformer を学習する","record 付きで計測し、profile.json を読む","形式と項目を見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import speedup  # noqa: E402
import trainer  # noqa: E402


class ProfileRecordTest(unittest.TestCase):
    def test_record_writes_profile_json(self):
        # {"責務":{"test_record_writes_profile_json":"record 付きの計測が profile.json を残し、形式と項目が揃う"}}
        with tempfile.TemporaryDirectory() as d:
            data = Path(d) / "t.txt"
            data.write_text("the quick brown fox jumps over the lazy dog. " * 40, encoding="utf-8")
            model = Path(d) / "m"
            trainer.train({"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 32,
                           "batch_size": 2, "seed": 0, "device": "cpu", "lr": 0.01, "steps": 2,
                           "dataset": str(data), "out_dir": str(model)})
            res = speedup.bench({"model_dir": str(model), "new_tokens": 4, "prompt_len": 8, "record": True})
            with open(model / "profile.json", encoding="utf-8") as f:
                prof = json.load(f)
            self.assertEqual(prof["format"], "open-llm-learner.profile")
            for key in ("recompute_sec", "cache_sec", "int8_cache_sec", "top1_agreement", "same_as_recompute"):
                self.assertIn(key, prof)
                self.assertEqual(prof[key], res[key])


if __name__ == "__main__":
    unittest.main()
