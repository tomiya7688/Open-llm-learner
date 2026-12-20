"""eviction_read_op（utility_eviction_read）の試験。一時ディレクトリだけを使い、GPU は使わない。"""

import datetime
import json
import os
import tempfile
import unittest

import eviction_read_op
import serve_main
import trainer
import vram_eviction_record


def _b(name, mb, idle):
    # 試験用のブロックを作る小さな補助関数。
    return {"name": name, "mb": mb, "idle_seconds": idle}


class EvictionReadOpTest(unittest.TestCase):
    # {"責務":{"EvictionReadOpTest":"退避計画の記録の読取り op の試験（記録あり・なし・不正な JSON と、読むだけで書かないこと）"},"処理":["一時ディレクトリに状態ファイルを用意する","op を呼んで結果と例外を確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時ディレクトリのみ"}}

    def test_record_present_returns_latest(self):
        # 記録が 2 件あれば、件数と最後の記録を返す（記録あり）
        blocks = [_b("a", 100, 10.0), _b("b", 200, 50.0)]
        now = datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "eviction_state.json")
            vram_eviction_record.record_eviction_plan(path, blocks, 150, "first", now=now)
            last = vram_eviction_record.record_eviction_plan(path, blocks, 150, "second", now=now)
            out = eviction_read_op.utility_eviction_read_op({"state_path": path})
        self.assertEqual(out["count"], 2)
        self.assertEqual(out["latest"], last)
        self.assertEqual(out["latest"]["requester"], "second")
        self.assertEqual(out["note"], "記録あり")
        self.assertEqual(out["state_path"], path)

    def test_no_record_file_returns_no_record(self):
        # 状態ファイルが無ければ「記録なし」を返す（例外にしない）
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "missing.json")
            out = eviction_read_op.utility_eviction_read_op({"state_path": path})
            self.assertFalse(os.path.exists(path))
        self.assertEqual(out, {"state_path": path, "count": 0, "latest": None, "note": "記録なし"})

    def test_empty_record_list_returns_no_record(self):
        # 記録の列が空の時も「記録なし」
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "empty.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump([], f)
            out = eviction_read_op.utility_eviction_read_op({"state_path": path})
        self.assertEqual(out["count"], 0)
        self.assertIsNone(out["latest"])
        self.assertEqual(out["note"], "記録なし")

    def test_invalid_json_is_input_error(self):
        # 壊れた JSON は trainer.InputError にする
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "broken.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write("[{\"at\": ")
            with self.assertRaises(trainer.InputError):
                eviction_read_op.utility_eviction_read_op({"state_path": path})

    def test_not_list_is_input_error(self):
        # 形が list でない（辞書など）時は InputError
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "dict.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"at": "x"}, f)
            with self.assertRaises(trainer.InputError):
                eviction_read_op.utility_eviction_read_op({"state_path": path})

    def test_non_dict_record_is_input_error(self):
        # 記録の要素が辞書でなければ InputError
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "bad_item.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump([1, 2], f)
            with self.assertRaises(trainer.InputError):
                eviction_read_op.utility_eviction_read_op({"state_path": path})

    def test_bad_state_path_is_input_error(self):
        # state_path の型が誤り・空の時は InputError（読みに行かない）
        for req in ({}, {"state_path": 3}, {"state_path": "   "}):
            with self.subTest(req=req):
                with self.assertRaises(trainer.InputError):
                    eviction_read_op.utility_eviction_read_op(req)

    def test_read_does_not_modify_file(self):
        # 読取りだけで、状態ファイルの中身は変わらない
        blocks = [_b("a", 100, 10.0)]
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "eviction_state.json")
            vram_eviction_record.record_eviction_plan(path, blocks, 50, "tester")
            with open(path, "rb") as f:
                before = f.read()
            eviction_read_op.utility_eviction_read_op({"state_path": path})
            with open(path, "rb") as f:
                after = f.read()
        self.assertEqual(before, after)

    def test_registered_in_ops_and_allowlist(self):
        # op の名前が OPS と serve_main の許可リスト（LEARN_OPS）に入っている
        self.assertIn("utility_eviction_read", eviction_read_op.OPS)
        self.assertIn("utility_eviction_read", serve_main.LEARN_OPS)
        self.assertIs(eviction_read_op.OPS["utility_eviction_read"], eviction_read_op.utility_eviction_read_op)


if __name__ == "__main__":
    unittest.main()
