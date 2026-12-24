"""artifact_lifecycle（昇格・巻き戻し・整理の計画と実行）の単体試験。

すべて tempfile の一時フォルダの中だけで行う。ネットワークには触れない。
"""

import os
import tempfile
import unittest

from artifact_lifecycle import gc_apply, gc_plan, promote, rollback


# {"責務":"試験用に、ファイルを相対パスの内容どおりに作る","処理":["親フォルダを作る","各ファイルの中身を書く"],"引数":{"root":"作る先のフォルダ（str）","files":"相対パスから中身への dict"},"戻り値":{"型":"なし","内容":"ファイルを作る"},"副作用":{"ファイル":"root の下にファイルを作る","通信":"なし"},"エラー":"なし"}
def _write_files(root, files):
    for rel, text in files.items():
        full = os.path.join(root, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(text)


# {"責務":"フォルダの下の通常ファイルの内容を、相対パスの dict にして返す","処理":["os.walk で全ファイルを読む"],"引数":{"root":"読むフォルダ（str）"},"戻り値":{"型":"dict","内容":"相対パスから中身への dict"},"副作用":{"ファイル":"読むだけ","通信":"なし"},"エラー":"なし"}
def _read_tree(root):
    out = {}
    for dirpath, _dirs, names in os.walk(root):
        for name in names:
            full = os.path.join(dirpath, name)
            with open(full, encoding="utf-8") as handle:
                out[os.path.relpath(full, root)] = handle.read()
    return out


class PromoteTest(unittest.TestCase):
    # 試験の前に一時フォルダと候補・正本を用意する。
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = self._tmp.name
        self.cand = os.path.join(self.base, "cand")
        self.canon = os.path.join(self.base, "canon")
        self.backup = os.path.join(self.base, "backup")
        _write_files(self.cand, {"model.bin": "new", "sub/meta.json": "{}"})

    # 試験の後に一時フォルダを消す。
    def tearDown(self):
        self._tmp.cleanup()

    # 正本が無ければ作られ、候補の全ファイルがコピーされることを確かめる。
    def test_promote_copies_all_files_into_new_canonical(self):
        result = promote(self.cand, self.canon)
        self.assertEqual(_read_tree(self.canon), {"model.bin": "new", "sub/meta.json": "{}"})
        self.assertEqual(sorted(result["promoted"]), ["model.bin", os.path.join("sub", "meta.json")])
        self.assertEqual(result["backed_up"], [])

    # backup_dir を指定すると、置き換え前の正本が退避されることを確かめる。
    def test_promote_backs_up_previous_canonical(self):
        _write_files(self.canon, {"model.bin": "old"})
        result = promote(self.cand, self.canon, self.backup)
        self.assertEqual(result["backed_up"], ["model.bin"])
        self.assertEqual(_read_tree(self.backup), {"model.bin": "old"})
        self.assertEqual(_read_tree(self.canon)["model.bin"], "new")

    # 一時ファイルが残らないことを確かめる（置き換えは同じフォルダ内の os.replace）。
    def test_promote_leaves_no_temp_files(self):
        promote(self.cand, self.canon)
        for _dirpath, _dirs, names in os.walk(self.canon):
            for name in names:
                self.assertFalse(name.startswith(".tmp-"), name)

    # 候補と正本が重なる時は拒否し、何も書かないことを確かめる。
    def test_promote_refuses_overlap(self):
        inner = os.path.join(self.cand, "canon")
        with self.assertRaises(ValueError):
            promote(self.cand, inner)
        self.assertFalse(os.path.exists(inner))

    # 正本の中のリンクが外を指す時は拒否し、外へ書かないことを確かめる。
    def test_promote_refuses_symlink_escape(self):
        outside = os.path.join(self.base, "outside")
        os.makedirs(outside)
        os.makedirs(self.canon)
        os.symlink(outside, os.path.join(self.canon, "sub"))
        with self.assertRaises(ValueError):
            promote(self.cand, self.canon)
        self.assertEqual(os.listdir(outside), [])

    # 候補の中にリンクがあれば拒否することを確かめる。
    def test_promote_refuses_symlink_in_candidate(self):
        os.symlink(os.path.join(self.base, "x"), os.path.join(self.cand, "link"))
        with self.assertRaises(ValueError):
            promote(self.cand, self.canon)

    # 候補が無い・空の文字列の時は ValueError になることを確かめる。
    def test_promote_refuses_missing_or_empty_paths(self):
        with self.assertRaises(ValueError):
            promote(os.path.join(self.base, "none"), self.canon)
        with self.assertRaises(ValueError):
            promote("", self.canon)


class RollbackTest(unittest.TestCase):
    # 試験の前に一時フォルダを用意し、退避先と正本を作る。
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = self._tmp.name
        self.canon = os.path.join(self.base, "canon")
        self.backup = os.path.join(self.base, "backup")
        _write_files(self.canon, {"model.bin": "new"})
        _write_files(self.backup, {"model.bin": "old"})

    # 試験の後に一時フォルダを消す。
    def tearDown(self):
        self._tmp.cleanup()

    # 退避先の内容で正本が戻り、退避先は変わらないことを確かめる。
    def test_rollback_restores_and_keeps_backup(self):
        result = rollback(self.canon, self.backup)
        self.assertEqual(result["restored"], ["model.bin"])
        self.assertEqual(_read_tree(self.canon), {"model.bin": "old"})
        self.assertEqual(_read_tree(self.backup), {"model.bin": "old"})

    # 退避先が空なら ValueError になり、正本は変わらないことを確かめる。
    def test_rollback_refuses_empty_backup(self):
        empty = os.path.join(self.base, "empty")
        os.makedirs(empty)
        with self.assertRaises(ValueError):
            rollback(self.canon, empty)
        self.assertEqual(_read_tree(self.canon), {"model.bin": "new"})

    # 退避先と正本が重なる時は拒否することを確かめる。
    def test_rollback_refuses_overlap(self):
        nested = os.path.join(self.canon, "backup")
        _write_files(nested, {"model.bin": "x"})
        with self.assertRaises(ValueError):
            rollback(self.canon, nested)


class GcPlanTest(unittest.TestCase):
    # 試験の前に一時フォルダを用意し、四つの成果物フォルダを古い順に作る。
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = self._tmp.name
        self.dirs = []
        for index in range(4):
            path = os.path.join(self.base, f"art{index}")
            _write_files(path, {"f.bin": str(index)})
            # 更新時刻を index の順に新しくする（art0 が最も古い）
            os.utime(path, (1000 + index, 1000 + index))
            self.dirs.append(path)

    # 試験の後に一時フォルダを消す。
    def tearDown(self):
        self._tmp.cleanup()

    # 新しい keep_count 件を残し、残りを削除候補にすることを確かめる。
    def test_keeps_newest_and_plans_rest(self):
        plan = gc_plan(self.dirs, 2)
        self.assertEqual(sorted(plan["keep"]), sorted(self.dirs[2:]))
        self.assertEqual(sorted(plan["delete"]), sorted(self.dirs[:2]))

    # gc_plan は何も消さないことを確かめる。
    def test_plan_does_not_delete(self):
        gc_plan(self.dirs, 0)
        for path in self.dirs:
            self.assertTrue(os.path.isdir(path))

    # 保護されたフォルダは件数に関係なく残ることを確かめる。
    def test_protected_are_always_kept(self):
        plan = gc_plan(self.dirs, 0, protected=[self.dirs[0]])
        self.assertIn(os.path.realpath(self.dirs[0]), plan["keep"])
        self.assertNotIn(os.path.realpath(self.dirs[0]), plan["delete"])
        self.assertEqual(plan["protected"], [os.path.realpath(self.dirs[0])])

    # 不正な引数は ValueError になることを確かめる。
    def test_invalid_arguments_raise_value_error(self):
        with self.assertRaises(ValueError):
            gc_plan(self.dirs, -1)
        with self.assertRaises(ValueError):
            gc_plan(self.dirs, True)
        with self.assertRaises(ValueError):
            gc_plan("not-a-list", 1)
        with self.assertRaises(ValueError):
            gc_plan([os.path.join(self.base, "missing")], 1)


class GcApplyTest(unittest.TestCase):
    # 試験の前に一時フォルダを用意し、根の下に三つの成果物フォルダを作る。
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = self._tmp.name
        self.root = os.path.join(self.base, "root")
        self.dirs = []
        for index in range(3):
            path = os.path.join(self.root, f"art{index}")
            _write_files(path, {"f.bin": str(index)})
            os.utime(path, (1000 + index, 1000 + index))
            self.dirs.append(path)

    # 試験の後に一時フォルダを消す。
    def tearDown(self):
        self._tmp.cleanup()

    # 計画の削除候補だけが消え、残す側は残ることを確かめる。
    def test_apply_deletes_only_planned_paths(self):
        plan = gc_plan(self.dirs, 1)
        result = gc_apply(plan, self.root)
        self.assertEqual(sorted(result["deleted"]), sorted(plan["delete"]))
        for path in plan["delete"]:
            self.assertFalse(os.path.exists(path))
        for path in plan["keep"]:
            self.assertTrue(os.path.isdir(path))

    # 根の外のパスが計画に混じっていれば、何も消さずに拒否することを確かめる。
    def test_apply_refuses_path_outside_root_and_deletes_nothing(self):
        outside = os.path.join(self.base, "outside")
        os.makedirs(outside)
        plan = {"keep": [], "delete": [self.dirs[0], outside]}
        with self.assertRaises(ValueError):
            gc_apply(plan, self.root)
        self.assertTrue(os.path.isdir(self.dirs[0]))
        self.assertTrue(os.path.isdir(outside))

    # 根そのものを消す計画は拒否することを確かめる。
    def test_apply_refuses_root_itself(self):
        with self.assertRaises(ValueError):
            gc_apply({"keep": [], "delete": [self.root]}, self.root)
        self.assertTrue(os.path.isdir(self.root))

    # keep に入っているパスは計画に混じっていても消さないことを確かめる。
    def test_apply_refuses_path_also_in_keep(self):
        with self.assertRaises(ValueError):
            gc_apply({"keep": [self.dirs[0]], "delete": [self.dirs[0]]}, self.root)
        self.assertTrue(os.path.isdir(self.dirs[0]))

    # plan の形が不正なら ValueError になることを確かめる。
    def test_apply_refuses_malformed_plan(self):
        with self.assertRaises(ValueError):
            gc_apply("delete", self.root)
        with self.assertRaises(ValueError):
            gc_apply({"keep": []}, self.root)


if __name__ == "__main__":
    unittest.main()
