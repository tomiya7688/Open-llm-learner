"""resume_state_write の単体試験。

正常な往復（書いて読み戻すと check_resume_state が ok）、途中失敗でも元の状態ファイルが壊れないこと、
不正な state の拒否（ValueError・ファイルを作らない）を検査する。
標準ライブラリの unittest と tempfile のみを使う。
"""

import json
import os
import tempfile
import unittest
from unittest import mock

from resume_state_check import check_resume_state
from resume_state_write import write_resume_state


# 正常な状態の基準値を返す。
def _valid_state() -> dict:
    return {"version": 1, "step": 120, "arch": "transformer", "checkpoint": "ckpt_000120.pt"}


class WriteResumeStateTest(unittest.TestCase):
    # 各試験に専用の一時フォルダを用意し、終わったら消す。
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.folder = self._tmp.name
        self.path = os.path.join(self.folder, "resume_state.json")

    def tearDown(self):
        self._tmp.cleanup()

    # 書いた状態を読み戻すと、値が一致し check_resume_state が ok になる。
    def test_round_trip_is_ok(self):
        write_resume_state(self.path, _valid_state())
        with open(self.path, encoding="utf-8") as f:
            loaded = json.load(f)
        self.assertEqual(loaded, _valid_state())
        self.assertTrue(check_resume_state(loaded)["ok"])

    # 既存の状態ファイルは、正常な新しい状態で置き換えられる。
    def test_overwrite_replaces_previous_state(self):
        write_resume_state(self.path, _valid_state())
        newer = dict(_valid_state(), step=240)
        write_resume_state(self.path, newer)
        with open(self.path, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["step"], 240)

    # 書き込みの途中で失敗しても、元の状態ファイルは変わらず、一時ファイルも残らない。
    def test_failure_keeps_original_file_intact(self):
        write_resume_state(self.path, _valid_state())
        with open(self.path, "rb") as f:
            original = f.read()

        # 置き換えの直前に OS エラーが起きた状況を再現する。
        with mock.patch("atomic_io.os.replace", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                write_resume_state(self.path, dict(_valid_state(), step=999))

        with open(self.path, "rb") as f:
            self.assertEqual(f.read(), original)
        self.assertEqual(os.listdir(self.folder), ["resume_state.json"])

    # 失敗時に元のファイルが無ければ、ファイルも一時ファイルも作られない。
    def test_failure_without_original_leaves_nothing(self):
        with mock.patch("atomic_io.os.replace", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                write_resume_state(self.path, _valid_state())
        self.assertEqual(os.listdir(self.folder), [])

    # 不正な state は ValueError になり、ファイルを作らない。
    def test_invalid_state_is_rejected_without_writing(self):
        bad_states = [
            {"version": 2, "step": 0, "arch": "a", "checkpoint": "c"},
            {"version": 1, "step": -1, "arch": "a", "checkpoint": "c"},
            {"version": 1, "step": 0, "arch": "", "checkpoint": "c"},
            {"version": 1, "step": 0, "arch": "a"},
            {"version": True, "step": 0, "arch": "a", "checkpoint": "c"},
        ]
        for bad in bad_states:
            with self.assertRaises(ValueError, msg=str(bad)):
                write_resume_state(self.path, bad)
        self.assertFalse(os.path.exists(self.path))
        self.assertEqual(os.listdir(self.folder), [])

    # 不正な state は、既存の状態ファイルを壊さない。
    def test_invalid_state_keeps_existing_file(self):
        write_resume_state(self.path, _valid_state())
        with open(self.path, "rb") as f:
            original = f.read()
        with self.assertRaises(ValueError):
            write_resume_state(self.path, {"version": 1, "step": "3", "arch": "a", "checkpoint": "c"})
        with open(self.path, "rb") as f:
            self.assertEqual(f.read(), original)

    # dict 以外を渡すと ValueError になる。
    def test_non_dict_raises_value_error(self):
        for bad in (None, [], "state", 1):
            with self.assertRaises(ValueError):
                write_resume_state(self.path, bad)
        self.assertFalse(os.path.exists(self.path))


if __name__ == "__main__":
    unittest.main()
