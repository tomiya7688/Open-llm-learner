#!/usr/bin/env python3
# 学習率の探索の設定ファイル実行（tools/cloud/tune_run.py）の試験。設定の読込み・必須鍵の拒否・表の表示を確かめる。
# {"責務":{"TuneRunTest":"設定ファイルから探索を実行し、表を表示でき、不正な設定を拒否することを確かめる"},
#  "処理":["一時フォルダに設定と小さなデータを作る","実行して表と最良の学習率が出ることを見る","必須鍵が無い設定を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SPEC = importlib.util.spec_from_file_location("tune_run", ROOT / "tools" / "cloud" / "tune_run.py")
tune_run = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tune_run)


class TuneRunTest(unittest.TestCase):
    # {"責務":{"TuneRunTest":"設定ファイルからの探索と拒否を確かめる"},"処理":["一時フォルダを用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダとデータを作る"},"処理":["テキストを書く"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 40, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_runs_from_settings_and_prints_table(self):
        # 設定ファイルから探索を実行し、表と最良の学習率を表示する
        settings = self.root / "tune.json"
        settings.write_text(json.dumps({
            "arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
            "batch_size": 4, "seed": 0, "device": "cpu", "steps": 10, "lrs": [0.01, 0.1],
            "dataset": str(self.data), "out_dir": str(self.root / "out")}), encoding="utf-8")
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = tune_run.main(["tune_run.py", str(settings)])
        self.assertEqual(code, 0)
        self.assertIn("最良の学習率", buf.getvalue())
        self.assertIn("valid_loss", buf.getvalue())

    def test_refuses_missing_keys(self):
        # 必須の鍵（dataset・out_dir・lrs）が無い設定は拒否する
        settings = self.root / "bad.json"
        settings.write_text(json.dumps({"dataset": str(self.data)}), encoding="utf-8")
        with self.assertRaises(ValueError):
            tune_run.load_settings(str(settings))


if __name__ == "__main__":
    unittest.main()
