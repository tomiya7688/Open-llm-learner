"""wire_artifact_lifecycle_check.run の単体試験。

正常系（四つの action）、型の誤り、キー欠落、params が変化しないことを確かめる。
試験は tempfile の一時フォルダの中だけで行い、ネットワークには触れない。
"""

import copy
import os
import tempfile
import unittest

from wire_artifact_lifecycle_check import OP_NAME, run


class WireArtifactLifecycleCheckTest(unittest.TestCase):
    # 試験の前に一時フォルダを用意し、候補の成果物を作る。
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = self._tmp.name
        self.cand = os.path.join(self.base, "cand")
        self.canon = os.path.join(self.base, "canon")
        self.backup = os.path.join(self.base, "backup")
        os.makedirs(self.cand)
        with open(os.path.join(self.cand, "model.bin"), "w", encoding="utf-8") as handle:
            handle.write("new")

    # 試験の後に一時フォルダを消す。
    def tearDown(self):
        self._tmp.cleanup()

    # 操作の名前が定数どおりであることを確かめる。
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_artifact_lifecycle_op")

    # promote の正常系: 候補が正本へ昇格し、結果が result に包まれることを確かめる。
    def test_promote_action(self):
        result = run({"action": "promote", "candidate_dir": self.cand, "canonical_dir": self.canon})
        self.assertEqual(result["result"]["promoted"], ["model.bin"])
        with open(os.path.join(self.canon, "model.bin"), encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "new")

    # rollback の正常系: 退避先の内容で正本が戻ることを確かめる。
    def test_rollback_action(self):
        os.makedirs(self.canon)
        os.makedirs(self.backup)
        with open(os.path.join(self.canon, "model.bin"), "w", encoding="utf-8") as handle:
            handle.write("new")
        with open(os.path.join(self.backup, "model.bin"), "w", encoding="utf-8") as handle:
            handle.write("old")
        result = run({"action": "rollback", "canonical_dir": self.canon, "backup_dir": self.backup})
        self.assertEqual(result["result"]["restored"], ["model.bin"])
        with open(os.path.join(self.canon, "model.bin"), encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "old")

    # gc_plan の正常系: 計画が返り、何も消えないことを確かめる。
    def test_gc_plan_action_does_not_delete(self):
        result = run({"action": "gc_plan", "artifact_dirs": [self.cand], "keep_count": 0})
        self.assertEqual(result["result"]["delete"], [os.path.realpath(self.cand)])
        self.assertTrue(os.path.isdir(self.cand))

    # gc_apply の正常系: 計画の削除候補だけが消えることを確かめる。
    def test_gc_apply_action(self):
        plan = run({"action": "gc_plan", "artifact_dirs": [self.cand], "keep_count": 0})["result"]
        result = run({"action": "gc_apply", "plan": plan, "root": self.base})
        self.assertEqual(result["result"]["deleted"], [os.path.realpath(self.cand)])
        self.assertFalse(os.path.exists(self.cand))

    # dict 以外の入力は TypeError になることを確かめる。
    def test_non_dict_raises_type_error(self):
        for bad in (None, [1, 2], "promote", 3):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # action が無い・未知・文字列でない時は ValueError になることを確かめる。
    def test_bad_action_raises_value_error(self):
        for bad in ({}, {"action": "delete"}, {"action": 1}):
            with self.subTest(params=bad):
                with self.assertRaises(ValueError):
                    run(bad)

    # action ごとの必須キーが欠けている時は ValueError になることを確かめる。
    def test_missing_keys_raise_value_error(self):
        cases = {
            "promote": ("candidate_dir", "canonical_dir"),
            "rollback": ("canonical_dir", "backup_dir"),
            "gc_plan": ("artifact_dirs", "keep_count"),
            "gc_apply": ("plan", "root"),
        }
        full = {
            "candidate_dir": self.cand, "canonical_dir": self.canon, "backup_dir": self.backup,
            "artifact_dirs": [self.cand], "keep_count": 0, "plan": {"keep": [], "delete": []},
            "root": self.base,
        }
        for action, keys in cases.items():
            for key in keys:
                with self.subTest(action=action, missing=key):
                    partial = {k: v for k, v in full.items() if k in keys and k != key}
                    partial["action"] = action
                    with self.assertRaises(ValueError):
                        run(partial)

    # 型が合わない値は ValueError になることを確かめる。
    def test_wrong_types_raise_value_error(self):
        bad_params = [
            {"action": "promote", "candidate_dir": 1, "canonical_dir": self.canon},
            {"action": "promote", "candidate_dir": "", "canonical_dir": self.canon},
            {"action": "rollback", "canonical_dir": self.canon, "backup_dir": None},
            {"action": "gc_plan", "artifact_dirs": "x", "keep_count": 0},
            {"action": "gc_plan", "artifact_dirs": [self.cand], "keep_count": "1"},
            {"action": "gc_plan", "artifact_dirs": [self.cand], "keep_count": True},
            {"action": "gc_plan", "artifact_dirs": [self.cand], "keep_count": 0, "protected": "x"},
            {"action": "gc_apply", "plan": "delete", "root": self.base},
            {"action": "gc_apply", "plan": {"keep": [], "delete": []}, "root": 5},
        ]
        for bad in bad_params:
            with self.subTest(params=bad):
                with self.assertRaises(ValueError):
                    run(bad)

    # params が run の前後で変わらないことを確かめる。
    def test_params_are_not_modified(self):
        params = {"action": "gc_plan", "artifact_dirs": [self.cand], "keep_count": 0}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
