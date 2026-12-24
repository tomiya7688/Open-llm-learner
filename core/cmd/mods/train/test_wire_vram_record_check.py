# wire_vram_record_check の試験（unittest）。summarize（空の記録・件数と末尾・足りなかった件数）、plan（記録の追加と足りない時の記録）、
# 不正な入力（params の型違い・action 不明・state_path 不正・plan の必須キー欠落・requester 不正）、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_vram_record_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる。記録の場所は一時フォルダに作る"},
#  "処理":["空の記録ファイルでの summarize の件数が 0 になることを確かめる","記録がある時の件数・足りなかった件数・末尾の記録を確かめる","plan で記録が一件増え、結果の record を返すことを確かめる","plan で足りない時は enough が False で記録されることを確かめる","params の型違い・action 不明・state_path 不正が例外になることを確かめる","plan の必須キー欠落と requester の型違いが ValueError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"一時フォルダに記録ファイルを作るが、試験の後に消す","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import json
import os
import tempfile
import unittest

import wire_vram_record_check as wire

# 試験で使う退避候補（待機の長い順に並ぶ。合計 300 MB）
BLOCKS = [
    {"name": "a", "mb": 100, "idle_seconds": 10.0},
    {"name": "b", "mb": 200, "idle_seconds": 50.0},
]


class TestWireVramRecordCheck(unittest.TestCase):
    # {"責務":"run の正常系・異常系と OP_NAME を確かめる","処理":["各試験は一時フォルダの中の新しい記録ファイルで行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"一時フォルダを試験ごとに作って消す"},"エラー":{"AssertionError":"期待と異なる時"}}

    def setUp(self):
        # 試験ごとに一時フォルダを作り、記録ファイルの場所をそこに置く
        self._tmp = tempfile.TemporaryDirectory()
        # 固定の場所を一時フォルダに差し替え、呼び出し側は名前だけを渡す
        old_root = wire._STATE_ROOT
        wire._STATE_ROOT = self._tmp.name
        self.addCleanup(setattr, wire, "_STATE_ROOT", old_root)
        self.addCleanup(self._tmp.cleanup)
        self.state = "vram_records.json"

    def tearDown(self):
        # 一時フォルダを消す
        self._tmp.cleanup()

    # 正常系: 記録ファイルが無ければ summarize の件数は 0、末尾は None
    def test_summarize_empty_when_no_file(self):
        result = wire.run({"action": "summarize", "state_path": self.state})
        self.assertEqual(result, {"action": "summarize", "count": 0, "shortage_count": 0, "last": None})

    # 正常系: 記録がある時は件数・足りなかった件数・末尾の記録を返す
    def test_summarize_counts_records_and_shortage(self):
        records = [
            {"at": "t1", "requester": "x", "need_mb": 50, "evict": ["a"], "freed_mb": 100, "enough": True, "note": "n1"},
            {"at": "t2", "requester": "y", "need_mb": 900, "evict": ["a", "b"], "freed_mb": 300, "enough": False, "note": "n2"},
        ]
        with open(os.path.join(self._tmp.name, self.state), "w", encoding="utf-8") as f:
            json.dump(records, f)
        result = wire.run({"action": "summarize", "state_path": self.state})
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["shortage_count"], 1)
        self.assertEqual(result["last"], records[1])

    # 正常系: plan は退避計画を求めて記録を一件追加し、record を返す
    def test_plan_appends_record_and_returns_it(self):
        result = wire.run({"action": "plan", "state_path": self.state, "blocks": BLOCKS, "need_mb": 150, "requester": "tomiya"})
        self.assertEqual(result["action"], "plan")
        self.assertTrue(result["record"]["enough"])
        self.assertEqual(result["record"]["evict"], ["b"])
        self.assertEqual(result["record"]["freed_mb"], 200)
        self.assertEqual(result["record"]["requester"], "tomiya")
        with open(os.path.join(self._tmp.name, self.state), encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)), 1)

    # 境界: 必要量に届かない plan は例外にせず、enough が False の記録として残す
    def test_plan_records_shortage_without_error(self):
        result = wire.run({"action": "plan", "state_path": self.state, "blocks": BLOCKS, "need_mb": 1000, "requester": "tomiya"})
        self.assertFalse(result["record"]["enough"])
        self.assertEqual(result["record"]["evict"], ["b", "a"])
        summary = wire.run({"action": "summarize", "state_path": self.state})
        self.assertEqual(summary["shortage_count"], 1)

    # 異常系: params が dict でない時は TypeError
    def test_run_rejects_non_dict_params(self):
        with self.assertRaises(TypeError):
            wire.run(["summarize"])

    # 異常系: action が無い・不明な時、state_path が空や型違いの時は ValueError
    def test_state_path_must_be_a_plain_name(self):
        for bad in ("../x.json", "a/b.json", "/etc/x.json", "a\\b.json"):
            with self.assertRaises(ValueError):
                wire.run({"action": "summarize", "state_path": bad})

    def test_run_rejects_bad_action_and_state_path(self):
        with self.assertRaises(ValueError):
            wire.run({"state_path": self.state})
        with self.assertRaises(ValueError):
            wire.run({"action": "delete", "state_path": self.state})
        with self.assertRaises(ValueError):
            wire.run({"action": "summarize", "state_path": ""})
        with self.assertRaises(ValueError):
            wire.run({"action": "summarize", "state_path": 3})

    # 異常系: plan で blocks・need_mb・requester が欠けた時と、requester が空の時は ValueError
    def test_plan_rejects_missing_keys_and_bad_requester(self):
        with self.assertRaises(ValueError):
            wire.run({"action": "plan", "state_path": self.state, "need_mb": 10, "requester": "x"})
        with self.assertRaises(ValueError):
            wire.run({"action": "plan", "state_path": self.state, "blocks": BLOCKS, "requester": "x"})
        with self.assertRaises(ValueError):
            wire.run({"action": "plan", "state_path": self.state, "blocks": BLOCKS, "need_mb": 10})
        with self.assertRaises(ValueError):
            wire.run({"action": "plan", "state_path": self.state, "blocks": BLOCKS, "need_mb": 10, "requester": ""})

    # 異常系: 必要量が bool の時は plan_eviction の検査に従って ValueError
    def test_plan_rejects_bool_need_mb(self):
        with self.assertRaises(ValueError):
            wire.run({"action": "plan", "state_path": self.state, "blocks": BLOCKS, "need_mb": True, "requester": "x"})

    # 境界: OP_NAME の値が固定の名前である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_vram_record_op")


if __name__ == "__main__":
    unittest.main()
