# 待ち行列の登録に反復数を足したこと（U1323）の試験。反復数がある時は合計から見積もり、無い時は従来の粗い目安と注記が出ること、
# 反復数が負や整数でない時は ValueError になること、反復数の無い従来の待ち行列の振る舞いが変わらないことを確かめる。
# {"責務":{"module":"待ち行列の反復数の登録と、見積もりの計算・注記・検査を確かめる"},
#  "処理":["一時フォルダの状態ファイルに反復数つきで登録し、view の見積もりを求める","反復数の無い登録は従来の粗い目安と注記になることを確かめる","不正な反復数を ValueError にする"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダだけ"}}
import datetime
import json
import os
import tempfile
import unittest

import gpu_queue
import wait_estimate

T0 = datetime.datetime(2026, 12, 13, 0, 0, 0, tzinfo=datetime.timezone.utc)  # 試験の基準の時刻


# {"責務":{"QueueItersTest":"反復数の合計からの見積もり・粗い目安と注記・不正な反復数の拒否・従来の形の維持を確かめる"},"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダを作る"}}
class QueueItersTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダの中に、待ち行列の状態ファイルのパスを用意する"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "queue.json")

    # {"責務":{"_read_doc":"状態ファイルを JSON として読む（無ければ None）"},"引数":{},"戻り値":{"doc":"読んだ辞書、または None"},"副作用":{"ファイル":"読むだけ"}}
    def _read_doc(self):
        if not os.path.exists(self.path):
            return None
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    # {"責務":{"test_iters_give_estimate_from_total":"(a) 反復数がある時は、反復数の合計 × 1 反復の秒数で見積もり、注記は付かない"}}
    def test_iters_give_estimate_from_total(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0, iters=100)
        gpu_queue.enqueue(self.path, "carol", now=T0, iters=50)
        rows = gpu_queue.waiting_list_view(self.path, now=T0, seconds_per_iter=2.0)
        self.assertEqual([r["identifier"] for r in rows], ["bob", "carol"])
        # 合計 150 反復 × 2 秒 = 300 秒 = 5 分
        self.assertEqual([r["estimated_wait"] for r in rows], ["約5分（推定）", "約5分（推定）"])
        self.assertEqual([r["note"] for r in rows], [None, None])

    # {"責務":{"test_without_iters_uses_coarse_estimate_with_note":"(b) 反復数が無い時は件数 × 1 反復の秒数の粗い目安を使い、注記を付ける"}}
    def test_without_iters_uses_coarse_estimate_with_note(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0)
        gpu_queue.try_acquire(self.path, "carol", now=T0)
        rows = gpu_queue.waiting_list_view(self.path, now=T0, seconds_per_iter=60.0)
        # 件数 2 × 1 反復 × 60 秒 = 120 秒 = 2 分
        self.assertEqual([r["estimated_wait"] for r in rows], ["約2分（推定）", "約2分（推定）"])
        self.assertEqual([r["note"] for r in rows], [wait_estimate.ESTIMATE_NOTE, wait_estimate.ESTIMATE_NOTE])

    # {"責務":{"test_without_speed_stays_unknown":"(c) 1 反復の秒数が無い時は、反復数の有無によらず「不明」（注記は付けない）"}}
    def test_without_speed_stays_unknown(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0, iters=10)
        rows = gpu_queue.waiting_list_view(self.path, now=T0)
        self.assertEqual(rows[0]["estimated_wait"], "不明")
        self.assertIsNone(rows[0]["note"])

    # {"責務":{"test_legacy_state_without_iters_still_reads":"(d) 反復数の項目が無い従来の状態は、そのまま読めて見積もりは粗い目安になる"}}
    def test_legacy_state_without_iters_still_reads(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "holder": None, "waiting": ["bob", "carol"]}, f)
        rows = gpu_queue.waiting_list_view(self.path, now=T0, seconds_per_iter=30.0)
        self.assertEqual([r["identifier"] for r in rows], ["bob", "carol"])
        self.assertEqual(rows[0]["estimated_wait"], "約1分（推定）")
        self.assertEqual(rows[0]["note"], wait_estimate.ESTIMATE_NOTE)

    # {"責務":{"test_no_iters_keeps_file_shape":"(e) 反復数を渡さない登録は従来の形（iters の項目を書かない）で保存される"}}
    def test_no_iters_keeps_file_shape(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0)
        self.assertEqual(self._read_doc(), {"version": 1, "holder": {"user": "alice", "acquired_at": "2026-12-13T00:00:00Z"},
                                            "waiting": ["bob"]})

    # {"責務":{"test_acquire_drops_iters_entry":"(f) 待ちから占有に移った人の反復数の記録は外れる"}}
    def test_acquire_drops_iters_entry(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0, iters=7)
        gpu_queue.release(self.path, "alice", now=T0)
        self.assertTrue(gpu_queue.try_acquire(self.path, "bob", now=T0)["acquired"])
        self.assertNotIn("iters", self._read_doc())

    # {"責務":{"test_invalid_iters_raise_value_error":"(g) 反復数が負・非整数・真偽値の時は ValueError（GpuQueueError）になり、状態は変わらない"}}
    def test_invalid_iters_raise_value_error(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        for bad in (-1, 1.5, "10", True, float("nan")):
            with self.subTest(iters=bad):
                with self.assertRaises(ValueError):
                    gpu_queue.enqueue(self.path, "bob", now=T0, iters=bad)
                with self.assertRaises(ValueError):
                    gpu_queue.try_acquire(self.path, "bob", now=T0, iters=bad)
        self.assertEqual(self._read_doc()["waiting"], [])

    # {"責務":{"test_zero_iters_is_allowed":"(h) 反復数 0 は有効で、見積もりは 0 反復として計算される"}}
    def test_zero_iters_is_allowed(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0, iters=0)
        rows = gpu_queue.waiting_list_view(self.path, now=T0, seconds_per_iter=5.0)
        self.assertEqual(rows[0]["estimated_wait"], "約1分（推定）")
        self.assertIsNone(rows[0]["note"])


if __name__ == "__main__":
    unittest.main()
