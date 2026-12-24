#!/usr/bin/env python3
# エージェント設定の実行要求（A101）の試験。設定フォルダの中の相対パスだけを通し、外へ出るパスを拒否することを確かめる。
# {"責務":{"module":"agent_config_view.build_config_run_request の検査と要求の形を、一時フォルダで確かめる"},
#  "処理":["正しい相対パスは設定フォルダの中の絶対パスになる","絶対パス・.. ・空・NUL・非文字列を拒否する","シンボリックリンクで外へ出るパスを拒否する","実行や読み書きをしないことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く。agent や ngram は読まない（実行しない）"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_config_view  # noqa: E402


class BuildConfigRunRequestTest(unittest.TestCase):
    # {"責務":{"BuildConfigRunRequestTest":"要求の検査（正しい形・拒否・リンク・実行しないこと）を確かめる"},"処理":["一時フォルダを設定フォルダとして用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時の設定フォルダと、その外のフォルダを作る"},"処理":["設定フォルダと外のフォルダを作る"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        self.root = self.base / "agent_configs"
        self.root.mkdir()
        (self.root / "runs").mkdir()
        (self.root / "runs" / "night.json").write_text("{}", encoding="utf-8")
        self.outside = self.base / "outside"
        self.outside.mkdir()

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを片付ける"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_accepts_relative_path_inside_root(self):
        # {"責務":{"test_accepts_relative_path_inside_root":"設定フォルダの中の相対パスが config の絶対パスになることを見る"},"処理":["runs/night.json を渡す","config が設定フォルダの下の同じ場所を指すことを見る"],"引数":[],"戻り値":[]}
        req = agent_config_view.build_config_run_request(str(self.root), "runs/night.json")
        self.assertEqual(req, {"config": os.path.join(str(self.root), "runs", "night.json")})

    def test_adds_log_when_given(self):
        # {"責務":{"test_adds_log_when_given":"log を渡した時だけ log が要求に入ることを見る"},"処理":["log に記録の相対パスを渡す","要求に log が入り、無い時は入らないことを見る"],"引数":[],"戻り値":[]}
        req = agent_config_view.build_config_run_request(str(self.root), "runs/night.json", "logs/a.jsonl")
        self.assertEqual(req["log"], os.path.join(str(self.root), "logs", "a.jsonl"))
        self.assertNotIn("log", agent_config_view.build_config_run_request(str(self.root), "runs/night.json"))

    def test_rejects_bad_root(self):
        # {"責務":{"test_rejects_bad_root":"設定フォルダが空・相対パス・非文字列の時に拒否することを見る"},"処理":["空・相対・None を渡す","ValueError になることを見る"],"引数":[],"戻り値":[]}
        for bad in ("", "relative/dir", None, 3):
            with self.subTest(root=bad), self.assertRaises(ValueError):
                agent_config_view.build_config_run_request(bad, "runs/night.json")

    def test_rejects_bad_relative_paths(self):
        # {"責務":{"test_rejects_bad_relative_paths":"絶対パス・.. ・空・NUL・非文字列を拒否することを見る"},"処理":["拒否すべき値を順に渡す","どれも ValueError になることを見る"],"引数":[],"戻り値":[]}
        bad_values = [
            "", "   ", None, 5, ["runs/night.json"],
            "/etc/passwd", "\\windows\\x.json",
            "../outside/x.json", "runs/../../outside/x.json", "runs\\..\\..\\x.json",
            "runs/night\x00.json",
        ]
        for bad in bad_values:
            with self.subTest(rel=bad), self.assertRaises(ValueError):
                agent_config_view.build_config_run_request(str(self.root), bad)

    def test_rejects_bad_log_path(self):
        # {"責務":{"test_rejects_bad_log_path":"log も同じ規則で拒否されることを見る"},"処理":["log に .. を含む相対パスを渡す","ValueError になることを見る"],"引数":[],"戻り値":[]}
        with self.assertRaises(ValueError):
            agent_config_view.build_config_run_request(str(self.root), "runs/night.json", "../x.jsonl")

    def test_rejects_symlink_escape(self):
        # {"責務":{"test_rejects_symlink_escape":"設定フォルダの中のリンクで外を指すパスを拒否することを見る"},"処理":["外のフォルダへのリンクを作る（作れない環境は飛ばす）","リンク越しの相対パスが ValueError になることを見る"],"引数":[],"戻り値":[]}
        link = self.root / "link"
        try:
            os.symlink(str(self.outside), str(link), target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("シンボリックリンクを作れない環境")
        with self.assertRaises(ValueError):
            agent_config_view.build_config_run_request(str(self.root), "link/x.json")

    def test_does_not_run_or_read_anything(self):
        # {"責務":{"test_does_not_run_or_read_anything":"要求を作る時にファイルを開かないことを見る（実行はこの関数の外の話）"},"処理":["open を差し替えて、開かれたら失敗させる","要求の鍵が config だけになることを見る"],"引数":[],"戻り値":[]}
        with mock.patch("builtins.open", side_effect=AssertionError("open は呼ばない")):
            req = agent_config_view.build_config_run_request(str(self.root), "runs/night.json")
        self.assertEqual(set(req), {"config"})


if __name__ == "__main__":
    unittest.main()
