#!/usr/bin/env python3
# 学習画面の「保存数の上限（keep_checkpoints）」と「容量の上限（checkpoint_max_bytes）」の入力欄が、学習の上限に渡ることを確かめる試験（W12）。
# 画面の入力欄の id と app.js の対応、画面の文字列から要求への変換（node で validateAdvanced を動かす）、学習での残す世代数を確かめる。
# {"責務":{"module":"gui/learn の上限の入力欄から trainer の上限までの配線を確かめる"},
#  "処理":["index.html に入力欄があることを確かめる","app.js の対応表と要求への変換を確かめる","node で画面の文字列から要求を作り、空は省略、不正は拒否されることを確かめる","要求の上限で小さな学習の残す世代数が決まることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import checkpoint_retention as cr  # noqa: E402

REPO = HERE.parents[3]  # parents[0] は mods。3 つ上がリポジトリの直下
INDEX_HTML = REPO / "gui" / "learn" / "index.html"
APP_JS = REPO / "gui" / "learn" / "app.js"

try:
    import torch  # noqa: F401
    import trainer
    HAVE_TORCH = True
except ImportError:
    HAVE_TORCH = False


# {"責務":{"_js_function":"app.js から、指定の関数の本体（先頭から次の区切り comment の直前まで）を文字列で取り出す"},
#  "処理":["function 名の位置を探す","次に現れる「  // {」の行頭までを切り出す"],
#  "引数":{"src":"app.js の全文","name":"関数名","stop":"終わりを示す区切りの文字列"},
#  "戻り値":{"text":"関数の文字列"},
#  "エラー":"見つからない時は AssertionError"}
def _js_function(src, name, stop):
    start = src.find("function " + name + "(")
    assert start >= 0, f"関数が見つかりません: {name}"
    end = src.find(stop, start)
    assert end >= 0, f"区切りが見つかりません: {name}"
    return src[start:end]


# {"責務":{"GuiLimitWiringTest":"学習画面の上限の入力欄が、学習の上限まで届くことを確かめる"}}
class GuiLimitWiringTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"画面の文字と一時フォルダを用意する"}}
        self.html = INDEX_HTML.read_text(encoding="utf-8")
        self.js = APP_JS.read_text(encoding="utf-8")
        self.dir = tempfile.mkdtemp(prefix="gui-limit-")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def test_inputs_exist_and_map_to_trainer_keys(self):
        # {"責務":{"test_inputs_exist_and_map_to_trainer_keys":"入力欄の id が画面にあり、対応表で学習の鍵に結ばれている"}}
        self.assertIn('id="t-ckpt-count"', self.html)
        self.assertIn('id="t-ckpt-bytes"', self.html)
        self.assertIn('keep_checkpoints: "t-ckpt-count"', self.js)
        self.assertIn('checkpoint_max_bytes: "t-ckpt-bytes"', self.js)
        self.assertIn('"keep_checkpoints", "checkpoint_max_bytes"', self.js)

    def test_screen_values_become_request(self):
        # {"責務":{"test_screen_values_become_request":"画面の文字列を node の validateAdvanced に通し、要求の値と空の省略、不正の拒否を確かめる"}}
        if shutil.which("node") is None:
            self.skipTest("node が必要")
        toint = _js_function(self.js, "toInt", "  function ")
        validate = _js_function(self.js, "validateAdvanced", "  // {\"責務\":\"評価の入力")
        limits = (APP_JS.parent / "learn_limits_form.js").read_text(encoding="utf-8")
        script = "var window = globalThis;\n" + limits + "\n" + toint + "\n" + validate + """
var cases = [
  { keep_checkpoints: "2", checkpoint_max_bytes: "4096" },
  { keep_checkpoints: "", checkpoint_max_bytes: "" },
  { keep_checkpoints: "0", checkpoint_max_bytes: "5" },
  { keep_checkpoints: "1", checkpoint_max_bytes: "x" }
];
var out = cases.map(function (v) {
  var req = { d_model: 16 };
  var errors = {};
  validateAdvanced(v, req, errors);
  return { req: req, errors: errors };
});
process.stdout.write(JSON.stringify(out));
"""
        path = os.path.join(self.dir, "check.js")
        with open(path, "w", encoding="utf-8") as f:
            f.write(script)
        res = subprocess.run(["node", path], capture_output=True, text=True, timeout=60)
        self.assertEqual(res.returncode, 0, res.stderr)
        out = json.loads(res.stdout)
        # 1 件目: 画面の値が数になって要求に入る
        self.assertEqual(out[0]["req"].get("keep_checkpoints"), 2)
        self.assertEqual(out[0]["req"].get("checkpoint_max_bytes"), 4096)
        self.assertEqual(out[0]["errors"], {})
        # 2 件目: 空は上限なしなので要求に入れない
        self.assertNotIn("keep_checkpoints", out[1]["req"])
        self.assertNotIn("checkpoint_max_bytes", out[1]["req"])
        self.assertEqual(out[1]["errors"], {})
        # 3・4 件目: 0 や数でない値は画面で拒否する
        self.assertIn("keep_checkpoints", out[2]["errors"])
        self.assertIn("checkpoint_max_bytes", out[3]["errors"])

    @unittest.skipUnless(HAVE_TORCH, "PyTorch が必要")
    def test_screen_limit_reaches_training(self):
        # {"責務":{"test_screen_limit_reaches_training":"画面から来た保存数の上限 2 で、小さな学習の最後に残る世代が 2 個以下になる"}}
        data = os.path.join(self.dir, "data.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcdefghij" * 300)
        out = os.path.join(self.dir, "out")
        # 画面は文字列の "2" を数にして送る（上の試験で確かめた変換）
        req = {"dataset": data, "out_dir": out, "skip_hardware_check": True,
               "steps": 12, "d_model": 16, "n_layer": 1, "n_head": 2, "context": 16, "batch_size": 4,
               "log_every": 1, "checkpoint_every": 2, "device": "cpu", "keep_checkpoints": 2,
               "checkpoint_keep_best": False}
        trainer.train(req)
        steps = [g[0] for g in cr.list_generations(out)]
        self.assertEqual(steps, [8, 10])


if __name__ == "__main__":
    unittest.main()
