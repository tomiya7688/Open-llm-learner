# model.pt と config.json の一組保存（atomic_io.atomic_write_group・atomic_save_model_pair・U430）の試験。
# {"責務":{"module":"置き換えの直前・途中で例外が出ても、読める新旧どちらかの組だけが残ることを確かめる"}}
import json
import os
import tempfile
import unittest
from unittest import mock

import torch

import atomic_io


# {"責務":{"AtomicPairTest":"一組の保存の正常系と、途中で止めた時の整合の試験"}}
class AtomicPairTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダと旧い組を用意する"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = self._tmp.name
        atomic_io.atomic_save_model_pair(self.dir, {"w": torch.ones(2)}, {"gen": "old"})

    # {"責務":{"_read":"フォルダの組を読み、(重みの値, config の世代) を返す"}}
    def _read(self):
        w = torch.load(os.path.join(self.dir, "model.pt"), weights_only=True)["w"]
        with open(os.path.join(self.dir, "config.json"), encoding="utf-8") as f:
            return float(w[0]), json.load(f)["gen"]

    # {"責務":{"test_roundtrip_and_no_leftovers":"正常に新しい組になり、一時・退避ファイルが残らない"}}
    def test_roundtrip_and_no_leftovers(self):
        self.assertEqual(self._read(), (1.0, "old"))
        atomic_io.atomic_save_model_pair(self.dir, {"w": torch.zeros(2)}, {"gen": "new"}, extra=[("tokenizer.json", b"{}")])
        self.assertEqual(self._read(), (0.0, "new"))
        self.assertEqual(sorted(os.listdir(self.dir)), ["config.json", "model.pt", "tokenizer.json"])

    # {"責務":{"test_failure_before_any_replace":"置き換えの直前（最初の os.replace）で落ちても旧い組のまま"}}
    def test_failure_before_any_replace(self):
        with mock.patch("atomic_io.os.replace", side_effect=OSError("直前で停止")):
            with self.assertRaises(OSError):
                atomic_io.atomic_save_model_pair(self.dir, {"w": torch.zeros(2)}, {"gen": "new"})
        self.assertEqual(self._read(), (1.0, "old"))
        self.assertEqual(sorted(os.listdir(self.dir)), ["config.json", "model.pt"])

    # {"責務":{"test_failure_between_replaces_rolls_back":"model.pt を置き換えた後、config.json の置き換えで落ちたら model.pt も旧に戻る"}}
    def test_failure_between_replaces_rolls_back(self):
        real = os.replace
        calls = []

        def flaky(src, dst):
            calls.append(dst)
            if len(calls) == 2:  # 二つ目（config.json）の置き換えで停止
                raise OSError("途中で停止")
            return real(src, dst)

        with mock.patch("atomic_io.os.replace", side_effect=flaky):
            with self.assertRaises(OSError):
                atomic_io.atomic_save_model_pair(self.dir, {"w": torch.zeros(2)}, {"gen": "new"})
        self.assertEqual(self._read(), (1.0, "old"))
        self.assertEqual(sorted(os.listdir(self.dir)), ["config.json", "model.pt"])

    # {"責務":{"test_failure_while_writing_keeps_old":"重みの書き込み中に落ちても旧い組のまま"}}
    def test_failure_while_writing_keeps_old(self):
        with mock.patch("torch.save", side_effect=RuntimeError("書き込み中")):
            with self.assertRaises(RuntimeError):
                atomic_io.atomic_save_model_pair(self.dir, {"w": torch.zeros(2)}, {"gen": "new"})
        self.assertEqual(self._read(), (1.0, "old"))
        self.assertEqual(sorted(os.listdir(self.dir)), ["config.json", "model.pt"])

    # {"責務":{"test_first_save_failure_leaves_nothing":"元に無い組の保存が途中で落ちたら、何も残さない"}}
    def test_first_save_failure_leaves_nothing(self):
        fresh = os.path.join(self.dir, "fresh")
        os.makedirs(fresh)
        real = os.replace
        calls = []

        def flaky(src, dst):
            calls.append(dst)
            if len(calls) == 2:
                raise OSError("途中で停止")
            return real(src, dst)

        with mock.patch("atomic_io.os.replace", side_effect=flaky):
            with self.assertRaises(OSError):
                atomic_io.atomic_save_model_pair(fresh, {"w": torch.zeros(2)}, {"gen": "new"})
        self.assertEqual(os.listdir(fresh), [])


if __name__ == "__main__":
    unittest.main()
