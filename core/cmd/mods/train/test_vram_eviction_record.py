"""vram_eviction_record.record_eviction_plan の試験。一時ディレクトリだけを使い、GPU は使わない。"""

import datetime
import json
import os
import tempfile
import unittest

from vram_eviction_record import record_eviction_plan


def _b(name, mb, idle):
    # 試験用のブロックを作る小さな補助関数。
    return {"name": name, "mb": mb, "idle_seconds": idle}


class RecordEvictionPlanTest(unittest.TestCase):
    # 足りる時と足りない時の両方で、計画の記録が一時ファイルに作られ、実行は止まらないことを確かめる。
    def test_record_is_written_to_temp_state_file(self):
        blocks = [_b("a", 100, 10.0), _b("b", 200, 50.0)]
        now = datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "eviction_state.json")

            # 1 件目: 足りる（b を退避して 200 MB 解放、need 150）
            first = record_eviction_plan(path, blocks, 150, "tester", now=now)
            self.assertTrue(first["enough"])
            self.assertEqual(first["evict"], ["b"])
            self.assertEqual(first["freed_mb"], 200)

            # 2 件目: 足りない（合計 300 MB、need 500）。例外にならず記録が残る
            second = record_eviction_plan(path, blocks, 500, "tester", now=now)
            self.assertFalse(second["enough"])
            self.assertIn("退避しきれない", second["note"])

            # ファイルには 2 件の記録が順に入っている
            with open(path, "r", encoding="utf-8") as f:
                records = json.load(f)
            self.assertEqual(len(records), 2)
            self.assertEqual(records[0]["at"], "2026-01-02T03:04:05Z")
            self.assertEqual(records[0]["requester"], "tester")
            self.assertEqual(records[1]["need_mb"], 500)
            self.assertFalse(records[1]["enough"])


if __name__ == "__main__":
    unittest.main()
