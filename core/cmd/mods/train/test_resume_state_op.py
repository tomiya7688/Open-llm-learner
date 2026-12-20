"""resume_state_op（再開ボタンの検査 op）の単体試験。

正常な状態ファイルは ok が真、版・型が不正な状態ファイルは ok が偽で errors に理由が入ること、
JSON でない・dict でない・フォルダや状態ファイルが無い時の扱いを検査する。
標準ライブラリの unittest と tempfile のみを使う。
"""

import json
import os
import tempfile
import unittest

import resume_state_op
import trainer


# 正常な状態の基準値を返す。
def _valid_state() -> dict:
    return {"version": 1, "step": 120, "arch": "transformer", "checkpoint": "ckpt_000120.pt"}


class ResumeStateOpTest(unittest.TestCase):
    # 各試験に専用の一時フォルダを用意し、終わったら消す。
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.folder = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    # 状態ファイルを書く（内容は文字列そのまま、または JSON）。
    def _write(self, text: str):
        with open(os.path.join(self.folder, resume_state_op.STATE_FILE_NAME), "w", encoding="utf-8") as fh:
            fh.write(text)

    # 状態ファイルの中身を読む（閉じ忘れを防ぐため with で読む）。
    def _read(self) -> str:
        with open(os.path.join(self.folder, resume_state_op.STATE_FILE_NAME), encoding="utf-8") as fh:
            return fh.read()

    def test_valid_state_is_ok(self):
        self._write(json.dumps(_valid_state()))
        result = resume_state_op.resume_state_check_op({"out_dir": self.folder})
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], [])

    def test_wrong_version_is_rejected_with_reason(self):
        state = dict(_valid_state(), version=2)
        self._write(json.dumps(state))
        result = resume_state_op.resume_state_check_op({"out_dir": self.folder})
        self.assertFalse(result["ok"])
        self.assertTrue(any("version" in e for e in result["errors"]))

    def test_bool_step_is_rejected(self):
        state = dict(_valid_state(), step=True)
        self._write(json.dumps(state))
        result = resume_state_op.resume_state_check_op({"out_dir": self.folder})
        self.assertFalse(result["ok"])

    def test_broken_json_is_rejected_not_raised(self):
        self._write("{ not json")
        result = resume_state_op.resume_state_check_op({"out_dir": self.folder})
        self.assertFalse(result["ok"])
        self.assertTrue(result["errors"])

    def test_non_object_json_is_rejected(self):
        self._write(json.dumps([1, 2, 3]))
        result = resume_state_op.resume_state_check_op({"out_dir": self.folder})
        self.assertFalse(result["ok"])

    def test_missing_state_file_is_input_error(self):
        with self.assertRaises(trainer.InputError):
            resume_state_op.resume_state_check_op({"out_dir": self.folder})

    def test_bad_out_dir_is_input_error(self):
        for req in ({}, {"out_dir": ""}, {"out_dir": "   "}, {"out_dir": 3}, "x"):
            with self.subTest(req=req):
                with self.assertRaises(trainer.InputError):
                    resume_state_op.resume_state_check_op(req)

    def test_op_does_not_change_the_file(self):
        self._write(json.dumps(dict(_valid_state(), version=9)))
        before = self._read()
        resume_state_op.resume_state_check_op({"out_dir": self.folder})
        after = self._read()
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
