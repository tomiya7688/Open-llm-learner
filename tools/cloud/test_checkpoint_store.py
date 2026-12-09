#!/usr/bin/env python3
# checkpoint_store の試験。ローカルの裸リポジトリを相手に、保存・取り戻し・古い版の置き換え・検証の失敗を確かめる（通信なし）。
# {"責務":{"CheckpointStoreTest":"専用ブランチへの保存と取り戻し、分割、sha256 検証、main などの拒否を確かめる"},
#  "処理":["一時フォルダに裸リポジトリと checkpoint.pt を作る","save → restore で同じバイト列になることを確かめる",
#    "2回目の save で前の版が残らないことを確かめる","壊れた部分・不正なブランチ名を拒否することを確かめる"],
#  "副作用":{"ファイル":"一時フォルダに書く（終了時に消える）"}}
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_store as cs  # noqa: E402


def git(args, cwd):
    # {"責務":{"git":"試験用に git を実行する"},"引数":{"args":"引数","cwd":"フォルダ"},"戻り値":"標準出力"}
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


class CheckpointStoreTest(unittest.TestCase):
    # {"責務":{"CheckpointStoreTest":"checkpoint_store の保存・取り戻し・検証"},"処理":["各試験は一時フォルダで行う"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        # {"責務":{"setUp":"裸リポジトリ・作業用・checkpoint のフォルダを作る"},"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.remote = root / "remote.git"
        git(["init", "--bare", "-q", str(self.remote)], cwd=root)
        self.remote_url = self.remote.as_uri()
        self.src = root / "src"
        self.src.mkdir()
        self.dst = root / "dst"
        self.work = root / "work"
        self.work.mkdir()
        self.payload = os.urandom(3 * 1024 * 1024 + 17)  # 分割の試験のため、少し大きい
        (self.src / cs.CKPT_NAME).write_bytes(self.payload)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_save_then_restore_gives_identical_bytes(self):
        # 保存して取り戻すと、元と同じバイト列になり、sha256 も一致する
        manifest = cs.save(str(self.src), self.remote_url, "training-checkpoints-test", str(self.work))
        self.assertEqual(manifest["sha256"], hashlib.sha256(self.payload).hexdigest())
        cs.restore(str(self.dst), self.remote_url, "training-checkpoints-test", str(self.work / "r"))
        self.assertEqual((self.dst / cs.CKPT_NAME).read_bytes(), self.payload)

    def test_large_file_is_split_into_parts_under_limit(self):
        # 分割の上限を小さくして、部分が上限を超えず、結合すると元に戻ることを確かめる
        parts = cs.split_file(str(self.src / cs.CKPT_NAME), str(self.work), chunk_bytes=1024 * 1024)
        self.assertEqual(len(parts), 4)
        self.assertTrue(all(p["bytes"] <= 1024 * 1024 for p in parts))
        joined = b"".join((self.work / p["name"]).read_bytes() for p in parts)
        self.assertEqual(joined, self.payload)

    def test_second_save_replaces_previous_version(self):
        # 2回目の保存では前の版の部分（4 個）が残らず、取り戻すと新しい版（2 個）になる
        mb = 1024 * 1024
        cs.save(str(self.src), self.remote_url, "training-checkpoints-test", str(self.work), chunk_bytes=mb)
        newer = os.urandom(mb + 5)
        (self.src / cs.CKPT_NAME).write_bytes(newer)
        cs.save(str(self.src), self.remote_url, "training-checkpoints-test", str(self.work / "w2"), chunk_bytes=mb)
        names = set(git(["--git-dir", str(self.remote), "ls-tree", "-r", "--name-only", "training-checkpoints-test"], cwd=self.work).split())
        self.assertIn("manifest.json", names)
        self.assertEqual(sorted(n for n in names if ".part" in n),
                         ["checkpoint.pt.part000", "checkpoint.pt.part001"])
        cs.restore(str(self.dst), self.remote_url, "training-checkpoints-test", str(self.work / "r"))
        self.assertEqual((self.dst / cs.CKPT_NAME).read_bytes(), newer)

    def test_protected_branch_names_are_refused(self):
        # main などの名前は、保存も取り戻しも拒否される
        for name in ("main", "master", "training-checkpoints/../main", "other"):
            with self.assertRaises(cs.StoreError):
                cs.save(str(self.src), self.remote_url, name, str(self.work))

    def test_corrupted_part_is_refused(self):
        # 保存後にリモートの部分が差し替わっていたら、取り戻しは拒否し、checkpoint.pt を作らない
        cs.save(str(self.src), self.remote_url, "training-checkpoints-test", str(self.work))
        # 部分の sha256 を manifest で食い違わせた版を、同じブランチに push し直す
        bad_manifest = json.loads(git(["--git-dir", str(self.remote), "show", "training-checkpoints-test:manifest.json"], cwd=self.work))
        bad_manifest["parts"][0]["sha256"] = "0" * 64
        stage = self.work / "bad"
        stage.mkdir()
        for p in bad_manifest["parts"]:
            (stage / p["name"]).write_bytes(git_bytes(["--git-dir", str(self.remote), "show", f"training-checkpoints-test:{p['name']}"], self.work))
        (stage / "manifest.json").write_text(json.dumps(bad_manifest), encoding="utf-8")
        gitdir = self.work / "bad.git"
        git(["init", "--bare", "-q", str(gitdir)], cwd=self.work)
        env = dict(os.environ, GIT_INDEX_FILE=str(self.work / "bad.index"))
        subprocess.run(["git", "--git-dir", str(gitdir), "--work-tree", str(stage), "add", "-A"], cwd=self.work, env=env, check=True)
        tree = subprocess.run(["git", "--git-dir", str(gitdir), "write-tree"], cwd=self.work, env=env,
                              capture_output=True, text=True, check=True).stdout.strip()
        commit = subprocess.run(["git", "--git-dir", str(gitdir), "-c", "user.name=t", "-c", "user.email=t@localhost", "commit-tree", tree, "-m", "bad"],
                                cwd=self.work, capture_output=True, text=True, check=True).stdout.strip()
        git(["--git-dir", str(gitdir), "push", "-f", self.remote_url, f"{commit}:refs/heads/training-checkpoints-test"], cwd=self.work)
        with self.assertRaises(cs.StoreError):
            cs.restore(str(self.dst), self.remote_url, "training-checkpoints-test", str(self.work / "r2"))
        self.assertFalse((self.dst / cs.CKPT_NAME).exists())


def git_bytes(args, cwd):
    # {"責務":{"git_bytes":"試験用に git の出力をバイト列で返す"},"引数":{"args":"引数","cwd":"フォルダ"},"戻り値":"バイト列"}
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=True).stdout


if __name__ == "__main__":
    unittest.main()
