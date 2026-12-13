# llama.cpp の確認の op（U941）の試験。偽の実行ファイルを一時ディレクトリに作って確かめる。取得やビルドはしない。
import os
import stat
import tempfile
import time
import unittest
from unittest import mock

import llama_check as m


# {"責務":{"_make_script":"一時ディレクトリに短いシェルスクリプトを作り、実行可能にしてそのパスを返す"},
#  "引数":{"dir":"作成先のディレクトリ","body":"スクリプトの本文"},"戻り値":{"path":"作ったスクリプトのパス"}}
def _make_script(dir, body):
    path = os.path.join(dir, "llama-cli")  # 偽の実行ファイル
    with open(path, "w", encoding="utf-8") as f:
        f.write("#!/bin/sh\n" + body + "\n")
    os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


class LlamaCheckTest(unittest.TestCase):
    # {"責務":{"test_env_fake_binary_is_available":"LLAMA_CPP_BIN に偽の実行ファイルを指定すると、available が true になることを確かめる"}}
    def test_env_fake_binary_is_available(self):
        with tempfile.TemporaryDirectory() as d:
            path = _make_script(d, 'echo "llama.cpp fake 1.0"')
            with mock.patch.dict(os.environ, {m.ENV_NAME: path}):
                res = m.llama_cpp_check_op({"op": "llama_cpp_check"})
        self.assertTrue(res["available"])
        self.assertEqual(res["path"], path)
        self.assertEqual(res["version"], "llama.cpp fake 1.0")
        self.assertTrue(res["hint"])

    # {"責務":{"test_missing_binary_gives_install_hint":"実行ファイルが無い時、available が false で導入の手順の hint が空でないことを確かめる"}}
    def test_missing_binary_gives_install_hint(self):
        with tempfile.TemporaryDirectory() as d:
            with mock.patch.dict(os.environ, {m.ENV_NAME: ""}), mock.patch.dict(os.environ, {"PATH": d}):
                res = m.llama_cpp_check_op({"op": "llama_cpp_check"})
        self.assertFalse(res["available"])
        self.assertIsNone(res["path"])
        self.assertIsNone(res["version"])
        self.assertTrue(res["hint"])
        self.assertIn("LLAMA_CPP_BIN", res["hint"])

    # {"責務":{"test_timeout_is_not_an_exception":"起動が時限を超えても例外にならず、available が false になることを確かめる"}}
    def test_timeout_is_not_an_exception(self):
        with tempfile.TemporaryDirectory() as d:
            path = _make_script(d, "exec sleep 5")
            with mock.patch.dict(os.environ, {m.ENV_NAME: path}), mock.patch.object(m, "TIMEOUT_SECONDS", 0.5):
                start = time.monotonic()
                res = m.llama_cpp_check_op({"op": "llama_cpp_check"})
                elapsed = time.monotonic() - start
        self.assertFalse(res["available"])
        self.assertEqual(res["path"], path)
        self.assertTrue(res["hint"])
        self.assertLess(elapsed, 4)


if __name__ == "__main__":
    unittest.main()
