#!/usr/bin/env python3
# 学習データの退避（U841）の試験。小さなモデルを CPU で数反復だけ学習する。
# {"責務":{"DataOffloadTest":"既定で従来どおり動き、有効で退避・読み戻しをしても結果が一致し、退避先が無ければ理由付きで拒否し、読み戻しは必要な区間だけを読むことを確かめる"},
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import data_offload  # noqa: E402
import spill  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw", "log_every": 1, "steps": 5}


# {"責務":{"_run"},"処理":["データを書き、小さな学習を 1 回走らせる"],"引数":{"root":"フォルダ","out":"保存先の名前","extra":"追加の要求"},
#  "戻り値":{"result":"学習の結果の辞書"}}
def _run(root, out, **extra):
    data = os.path.join(root, "data.txt")
    with open(data, "w", encoding="utf-8") as f:
        f.write("abcabcabc hello world " * 40)
    return trainer.train(dict(BASE, dataset=data, out_dir=os.path.join(root, out), **extra))


class DataOffloadTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"区間を小さくして、学習データが複数の区間に分かれる場合も試験する"}}
        self._chunk = data_offload.DEFAULT_CHUNK
        data_offload.DEFAULT_CHUNK = 64

    def tearDown(self):
        # {"責務":{"tearDown":"区間の大きさを元に戻す"}}
        data_offload.DEFAULT_CHUNK = self._chunk

    def test_default_disabled_does_not_offload(self):
        # {"責務":{"test_default_disabled_does_not_offload":"既定（無効）では退避せず、従来どおり最後まで動き、退避の要求でも何も書かない"}}
        with tempfile.TemporaryDirectory() as root:
            sp = os.path.join(root, "sp")
            os.mkdir(sp)
            seen = []
            orig = data_offload.make_data_store

            def spy(enabled, hook, tokens):
                out = orig(enabled, hook, tokens)
                seen.append(out is tokens)
                return out
            data_offload.make_data_store = spy
            try:
                r = _run(root, "a")
                r2 = _run(root, "b", spill_dir=sp, spill_limit_bytes=1 << 28)  # spill_data を付けない
            finally:
                data_offload.make_data_store = orig
            self.assertEqual(r["steps"], 5)
            self.assertTrue(all(seen))  # 無効の時は語彙の列をそのまま使う
            self.assertEqual(r["valid_loss"], r2["valid_loss"])
            files = [f for _, _, fs in os.walk(sp) for f in fs]
            self.assertEqual([f for f in files if f.startswith(data_offload.CHUNK_PREFIX)], [])  # 学習データは退避しない

    def test_enabled_matches_disabled_result(self):
        # {"責務":{"test_enabled_matches_disabled_result":"有効で退避・読み戻しをしても結果（検証の損失と曲線）が退避なしと一致する"}}
        with tempfile.TemporaryDirectory() as root:
            base = _run(root, "a")
            sp = os.path.join(root, "sp")
            os.mkdir(sp)
            calls = []
            orig = data_offload.DataStore.window

            def spy(self, start, length, cache=None):
                calls.append(start)
                return orig(self, start, length, cache)
            data_offload.DataStore.window = spy
            try:
                on = _run(root, "b", spill_dir=sp, spill_limit_bytes=1 << 28, spill_data=True)
            finally:
                data_offload.DataStore.window = orig
            self.assertEqual(len(calls), 5 * BASE["batch_size"])  # 反復ごとに batch 個の窓を読み戻す
            self.assertEqual(base["valid_loss"], on["valid_loss"])
            self.assertEqual(base["final_train_loss"], on["final_train_loss"])  # 最後の学習の損失も一致する

    def test_missing_spill_dir_rejected(self):
        # {"責務":{"test_missing_spill_dir_rejected":"退避先が無いまま有効にすると、退避先と spill_dir を含む理由付きで止める"}}
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(BaseException) as cm:
                _run(root, "c", spill_data=True)
            msg = str(cm.exception)
            self.assertIn("spill_dir", msg)
            self.assertIn("退避先", msg)

    def test_limit_too_small_rejected(self):
        # {"責務":{"test_limit_too_small_rejected":"上限に収まらない時は理由付きで止める"}}
        with tempfile.TemporaryDirectory() as root:
            sp = os.path.join(root, "sp")
            os.mkdir(sp)
            with self.assertRaises(BaseException) as cm:
                _run(root, "d", spill_dir=sp, spill_limit_bytes=64, spill_data=True)
            self.assertIn("退避", str(cm.exception))

    def test_reserved_leaves_no_room_rejected(self):
        # {"責務":{"test_reserved_leaves_no_room_rejected":"最適化の状態などの予約で上限の空きが無い時は、学習データを書かずに拒否する"}}
        with tempfile.TemporaryDirectory() as root:
            with spill.SpillArea(root, 1000) as area:
                tokens = torch.arange(100, dtype=torch.long)
                with self.assertRaises(data_offload.DataOffloadError) as cm:
                    data_offload.put_tokens(area, tokens, reserved_bytes=900)
                self.assertIn("上限", str(cm.exception))
                self.assertEqual(area.used(), 0)

    def test_put_and_window_reads_only_needed_chunks(self):
        # {"責務":{"test_put_and_window_reads_only_needed_chunks":"区間の境目をまたぐ範囲の値が元と一致し、必要な区間だけ読む"}}
        tokens = torch.arange(300, dtype=torch.long)
        with tempfile.TemporaryDirectory() as root:
            with spill.SpillArea(root, 1 << 20) as area:
                store = data_offload.put_tokens(area, tokens, chunk=64)
                self.assertEqual(len(store), 300)
                self.assertTrue(torch.equal(store.window(60, 10), tokens[60:70]))
                self.assertTrue(torch.equal(store.window(250, 50), tokens[250:300]))
                read = []
                orig = area.get

                def spy(name):
                    read.append(name)
                    return orig(name)
                area.get = spy
                try:
                    store.window(130, 5)
                finally:
                    area.get = orig
                self.assertEqual(read, ["data-2"])  # 130〜134 は 3 番目の区間だけ

    def test_out_of_range_window_rejected(self):
        # {"責務":{"test_out_of_range_window_rejected":"学習データの外の範囲は読まずに拒否する"}}
        with tempfile.TemporaryDirectory() as root:
            with spill.SpillArea(root, 1 << 20) as area:
                store = data_offload.put_tokens(area, torch.arange(10, dtype=torch.long))
                with self.assertRaises(data_offload.DataOffloadError):
                    store.window(5, 10)

    def test_write_failure_removes_written_chunks(self):
        # {"責務":{"test_write_failure_removes_written_chunks":"途中で書けなくても、書いた区間を残さず理由付きで拒否する"}}
        tokens = torch.arange(300, dtype=torch.long)
        with tempfile.TemporaryDirectory() as root:
            with spill.SpillArea(root, 1 << 20) as area:
                orig = area.put
                count = {"n": 0}

                def failing(name, data):
                    count["n"] += 1
                    if count["n"] == 3:
                        raise spill.SpillError("書き込みに失敗（試験）")
                    return orig(name, data)
                area.put = failing
                try:
                    with self.assertRaises(data_offload.DataOffloadError) as cm:
                        data_offload.put_tokens(area, tokens, chunk=64)
                finally:
                    area.put = orig
                self.assertIn("退避", str(cm.exception))
                self.assertEqual(area.used(), 0)
                self.assertEqual([n for n in os.listdir(area.root) if n.startswith("data-")], [])


if __name__ == "__main__":
    unittest.main()
