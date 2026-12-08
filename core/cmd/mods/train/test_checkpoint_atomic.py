#!/usr/bin/env python3
# 途中の状態（checkpoint）の保存が、途中で失敗しても既存の checkpoint を壊さないことを確かめる試験（U73）。
# {"責務":{"CheckpointAtomicTest":"保存が失敗しても既存の checkpoint が残り、一時ファイルも残らないことを確かめる"},
#  "処理":["正しい checkpoint を保存し、次の保存を torch.save の失敗で止め、元の内容と一時ファイルの有無を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import trainer  # noqa: E402


class CheckpointAtomicTest(unittest.TestCase):
    # {"責務":{"CheckpointAtomicTest":"checkpoint の保存が、失敗時に既存の内容を守ることを確かめる"}}

    def setUp(self):
        # {"責務":{"setUp":"小さなモデルと保存先を用意する"},"処理":["一時フォルダに checkpoint の保存先を作る"]}
        torch.manual_seed(0)
        self.dir = tempfile.mkdtemp(prefix="ckpt-test-")
        self.path = os.path.join(self.dir, "checkpoint.pt")
        self.model = torch.nn.Linear(2, 2)
        self.opt = torch.optim.SGD(self.model.parameters(), lr=0.1)
        self.gen = torch.Generator().manual_seed(1)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダの中身を消す"},"処理":["作ったファイルを消す"]}
        for name in os.listdir(self.dir):
            os.remove(os.path.join(self.dir, name))
        os.rmdir(self.dir)

    def save(self, step):
        # {"責務":{"save":"checkpoint を保存する補助"},"引数":{"step":"完了した step"}}
        trainer.save_checkpoint(self.path, self.model, self.opt, step, [], self.gen, {"arch": "t"})

    def test_failed_save_keeps_previous_checkpoint(self):
        # {"責務":{"test_failed_save_keeps_previous_checkpoint":"保存が失敗しても前の checkpoint の step が残ることを確かめる"}}
        self.save(10)
        with mock.patch.object(trainer.torch, "save", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.save(20)
        self.assertEqual(torch.load(self.path, weights_only=False)["step"], 10)

    def test_failed_save_leaves_no_temporary_file(self):
        # {"責務":{"test_failed_save_leaves_no_temporary_file":"書きかけの一時ファイルがあっても、失敗した時に消えることを確かめる"}}
        def partial_write(obj, path, *args, **kwargs):
            # {"責務":{"partial_write":"一時ファイルに書きかけを残してから失敗させる"},"引数":{"path":"一時ファイルのパス"}}
            with open(path, "wb") as f:
                f.write(b"partial")
            raise OSError("disk full")

        with mock.patch.object(trainer.torch, "save", side_effect=partial_write):
            with self.assertRaises(OSError):
                self.save(5)
        self.assertEqual(os.listdir(self.dir), [])


if __name__ == "__main__":
    unittest.main()
