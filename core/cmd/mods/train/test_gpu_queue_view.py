# 社内 GPU の待ち行列の一覧（U1306）の試験。待ち行列の状態は一時フォルダのファイルで作り、時刻は now で渡す。
# {"責務":{"module":"待ちの順番が登録順と一致すること・待ちが無い時は空の一覧になること・見積もりが無い時は「不明」になること・一覧の関数が待ち行列の状態を変えないことを確かめる"},
#  "処理":["待ち行列の関数で状態を作り、一覧の関数を呼ぶ","呼ぶ前後でファイルの中身とファイルの有無を比べる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダだけ"}}
import datetime
import os
import tempfile
import unittest

import gpu_queue

T0 = datetime.datetime(2026, 12, 13, 0, 0, 0, tzinfo=datetime.timezone.utc)  # 試験の基準の時刻


# {"責務":{"WaitingListViewTest":"待ちの順番・空の一覧・見積もりの表示・状態を変えないことを確かめる"},"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダを作る"}}
class WaitingListViewTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダの中に、待ち行列の状態ファイルのパスを用意する"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "queue.json")

    # {"責務":{"_read_bytes":"状態ファイルの中身を読む（無ければ None）"},"引数":{},"戻り値":{"raw":"中身のバイト列、または None"},"副作用":{"ファイル":"読むだけ"}}
    def _read_bytes(self):
        if not os.path.exists(self.path):
            return None
        with open(self.path, "rb") as f:
            return f.read()

    # {"責務":{"test_order_matches_registration":"(a) 待ちの順番は登録順と一致する（先頭の占有者の後ろに、登録した順で並ぶ）"}}
    def test_order_matches_registration(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "carol", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0)
        rows = gpu_queue.waiting_list_view(self.path, now=T0)
        self.assertEqual([r["identifier"] for r in rows], ["carol", "bob"])
        self.assertEqual([r["position"] for r in rows], [1, 2])

    # {"責務":{"test_empty_when_nobody_waits":"(b) 待ちが無い時は空の一覧になる（占有者だけの時も、ファイルが無い時も）"}}
    def test_empty_when_nobody_waits(self):
        self.assertEqual(gpu_queue.waiting_list_view(self.path, now=T0), [])
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        self.assertEqual(gpu_queue.waiting_list_view(self.path, now=T0), [])

    # {"責務":{"test_estimate_is_unknown_without_value":"(c) 見積もりの値が無い時は「不明」と表示する"}}
    def test_estimate_is_unknown_without_value(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0)
        rows = gpu_queue.waiting_list_view(self.path, now=T0)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["estimated_wait"], "不明")

    # {"責務":{"test_format_estimate_marks_estimate":"(d) 見積もりの値がある時は、推定と明記した分数で表す"}}
    def test_format_estimate_marks_estimate(self):
        self.assertEqual(gpu_queue._format_estimate(None), "不明")
        self.assertEqual(gpu_queue._format_estimate(600), "約10分（推定）")
        self.assertEqual(gpu_queue._format_estimate(10), "約1分（推定）")

    # {"責務":{"test_view_does_not_change_state":"(e) 一覧を読んでも待ち行列の状態は変わらない（ファイルの中身・有無が呼ぶ前後で同じ）"}}
    def test_view_does_not_change_state(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0)
        before = self._read_bytes()
        later = T0 + datetime.timedelta(hours=gpu_queue.RESIDUE_HOURS + 1)  # 占有の期限を過ぎた時刻でも書き換えない
        gpu_queue.waiting_list_view(self.path, now=later)
        self.assertEqual(self._read_bytes(), before)

    # {"責務":{"test_view_does_not_create_file":"(f) 状態ファイルが無い時は作らず、空の一覧を返す"}}
    def test_view_does_not_create_file(self):
        self.assertEqual(gpu_queue.waiting_list_view(self.path, now=T0), [])
        self.assertFalse(os.path.exists(self.path))


if __name__ == "__main__":
    unittest.main()
