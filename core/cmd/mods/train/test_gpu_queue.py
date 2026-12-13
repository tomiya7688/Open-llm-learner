# 社内 GPU の順番待ち（待ち行列）と占有（U944）の試験。時刻は引数で渡し、待ちは使わない。
# {"責務":{"module":"同時に 1 件だけ占有すること・解放後に次の人が取れること・残骸の期限切れ・一般の人は使わないこと・状態に token を含めないことを確かめる"},
#  "処理":["待ち行列の関数を一時フォルダのファイルに対して直接呼ぶ","時刻は now で渡して期限を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダだけ"}}
import datetime
import json
import os
import tempfile
import unittest

import gpu_queue

T0 = datetime.datetime(2026, 12, 13, 0, 0, 0, tzinfo=datetime.timezone.utc)  # 試験の基準の時刻


# {"責務":{"GpuQueueTest":"待ち行列の占有・解放・残骸の期限切れ・一般の人・状態の形を確かめる"},"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダを作る"}}
class GpuQueueTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダの中に、待ち行列の状態ファイルのパスを用意する"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "queue.json")

    # {"責務":{"test_second_user_cannot_acquire_while_first_holds":"(a) 1 人目が占有している間は、2 人目が取れず順番待ちになる"}}
    def test_second_user_cannot_acquire_while_first_holds(self):
        first = gpu_queue.try_acquire(self.path, "alice", now=T0)
        self.assertTrue(first["acquired"])
        second = gpu_queue.try_acquire(self.path, "bob", now=T0)
        self.assertFalse(second["acquired"])
        self.assertEqual(second["position"], 1)
        self.assertEqual(second["holder"], "alice")
        self.assertIn("順番待ち", second["reason"])

    # {"責務":{"test_second_user_acquires_after_release":"(b) 1 人目が解放すると、待っていた 2 人目が取れる"}}
    def test_second_user_acquires_after_release(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        self.assertFalse(gpu_queue.try_acquire(self.path, "bob", now=T0)["acquired"])
        self.assertEqual(gpu_queue.release(self.path, "alice", now=T0)["released"], True)
        got = gpu_queue.try_acquire(self.path, "bob", now=T0)
        self.assertTrue(got["acquired"])
        self.assertEqual(got["holder"], "bob")

    # {"責務":{"test_release_by_other_user_is_ignored":"占有者以外の解放では占有が変わらない"}}
    def test_release_by_other_user_is_ignored(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        self.assertFalse(gpu_queue.release(self.path, "bob", now=T0)["released"])
        self.assertEqual(gpu_queue.status(self.path, now=T0)["holder"], "alice")

    # {"責務":{"test_fifo_order_is_kept":"先に待った人が先に取れ、後から来た人は前の人の後になる"}}
    def test_fifo_order_is_kept(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0)
        carol = gpu_queue.try_acquire(self.path, "carol", now=T0)
        self.assertEqual(carol["position"], 2)
        gpu_queue.release(self.path, "alice", now=T0)
        # 空いても、先頭の bob より後の carol は取れない
        self.assertFalse(gpu_queue.try_acquire(self.path, "carol", now=T0)["acquired"])
        self.assertTrue(gpu_queue.try_acquire(self.path, "bob", now=T0)["acquired"])

    # {"責務":{"test_stale_holder_expires_after_six_hours":"(c) 占有者の記録が 6 時間を過ぎた残骸は期限切れとして、次の人が取れる"}}
    def test_stale_holder_expires_after_six_hours(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)  # 占有者が異常終了して解放されない
        later = T0 + datetime.timedelta(hours=5, minutes=59)
        self.assertFalse(gpu_queue.try_acquire(self.path, "bob", now=later)["acquired"])
        expired = T0 + datetime.timedelta(hours=6)
        got = gpu_queue.try_acquire(self.path, "bob", now=expired)
        self.assertTrue(got["acquired"])
        self.assertEqual(got["holder"], "bob")

    # {"責務":{"test_sweep_clears_only_expired_residue":"期限切れの掃除は、期限切れの占有の時だけ外し、結果を返す"}}
    def test_sweep_clears_only_expired_residue(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        self.assertFalse(gpu_queue.sweep(self.path, now=T0 + datetime.timedelta(hours=1))["expired"])
        self.assertTrue(gpu_queue.sweep(self.path, now=T0 + datetime.timedelta(hours=7))["expired"])
        self.assertIsNone(gpu_queue.status(self.path, now=T0 + datetime.timedelta(hours=7))["holder"])

    # {"責務":{"test_general_user_does_not_use_queue":"(d) 利用者の指定が無い一般の人は、待ち行列を使わず、ファイルも作らない"}}
    def test_general_user_does_not_use_queue(self):
        got = gpu_queue.try_acquire(self.path, None, now=T0)
        self.assertTrue(got["acquired"])
        self.assertFalse(got["used"])
        self.assertFalse(os.path.exists(self.path))
        self.assertFalse(gpu_queue.release(self.path, None, now=T0)["released"])
        self.assertFalse(os.path.exists(self.path))

    # {"責務":{"test_status_has_no_token":"(e) status は占有者と待ちの利用者名・位置だけを返し、token を含まない"}}
    def test_status_has_no_token(self):
        gpu_queue.try_acquire(self.path, "alice", now=T0)
        gpu_queue.try_acquire(self.path, "bob", now=T0)
        st = gpu_queue.status(self.path, now=T0)
        self.assertEqual(st["holder"], "alice")
        self.assertEqual(st["waiting"], [{"position": 1, "user": "bob"}])
        self.assertEqual(st["waiting_count"], 1)
        text = json.dumps(st, ensure_ascii=False).lower()
        self.assertNotIn("token", text)
        self.assertNotIn("holder_token", text)

    # {"責務":{"test_status_without_file_is_empty_and_creates_nothing":"ファイルが無い時の status は空の状態を返し、ファイルを作らない"}}
    def test_status_without_file_is_empty_and_creates_nothing(self):
        st = gpu_queue.status(self.path, now=T0)
        self.assertIsNone(st["holder"])
        self.assertEqual(st["waiting"], [])
        self.assertFalse(os.path.exists(self.path))

    # {"責務":{"test_invalid_user_name_is_rejected":"形の不正な利用者名は待ち行列に入れない"}}
    def test_invalid_user_name_is_rejected(self):
        with self.assertRaises(gpu_queue.GpuQueueError):
            gpu_queue.try_acquire(self.path, "bad name!", now=T0)
        with self.assertRaises(gpu_queue.GpuQueueError):
            gpu_queue.enqueue(self.path, "", now=T0)

    # {"責務":{"test_broken_state_file_is_refused":"壊れた状態ファイルは占有を与えず、安全側で止める"}}
    def test_broken_state_file_is_refused(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{not json")
        with self.assertRaises(gpu_queue.GpuQueueError):
            gpu_queue.try_acquire(self.path, "alice", now=T0)


if __name__ == "__main__":
    unittest.main()
