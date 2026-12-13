# Ollama への取り込みの案内と確認（U951）の試験。偽の ollama を一時ディレクトリに作って確かめる。ollama は起動しない。
import os
import stat
import tempfile
import unittest

import runtime_install as m


# {"責務":{"_make_fake_ollama":"一時ディレクトリに偽の ollama の実行ファイルを作る"},
#  "引数":{"dir":"作成先のディレクトリ"},"戻り値":{"dir":"偽の ollama を置いたディレクトリ（PATH の代わりに使う）"}}
def _make_fake_ollama(dir):
    os.makedirs(dir, exist_ok=True)
    path = os.path.join(dir, "ollama")  # 偽の実行ファイル
    with open(path, "w", encoding="utf-8") as f:
        f.write("#!/bin/sh\necho fake\n")
    os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return dir


class RuntimeInstallTest(unittest.TestCase):
    # {"責務":{"test_missing_ollama_gives_hint":"ollama が無い時、ollama_found が false で hint が空でないことを確かめる"}}
    def test_missing_ollama_gives_hint(self):
        with tempfile.TemporaryDirectory() as d:
            modelfile = os.path.join(d, "Modelfile")
            with open(modelfile, "w", encoding="utf-8") as f:
                f.write("FROM ./model.gguf\n")
            empty = os.path.join(d, "empty")  # ollama を置かない探索先
            os.mkdir(empty)
            res = m.runtime_install(modelfile, search_path=empty)
        self.assertFalse(res["ollama_found"])
        self.assertTrue(res["hint"])
        self.assertIn("公式の案内", res["hint"])

    # {"責務":{"test_fake_ollama_is_found":"偽の ollama を探索先に置くと、ollama_found が true になることを確かめる"}}
    def test_fake_ollama_is_found(self):
        with tempfile.TemporaryDirectory() as d:
            modelfile = os.path.join(d, "Modelfile")
            with open(modelfile, "w", encoding="utf-8") as f:
                f.write("FROM ./model.gguf\n")
            bindir = _make_fake_ollama(os.path.join(d, "bin"))
            res = m.runtime_install(modelfile, search_path=bindir)
        self.assertTrue(res["ollama_found"])
        self.assertTrue(res["hint"])

    # {"責務":{"test_missing_modelfile_asks_for_export":"Modelfile が無い時、hint が書き出しを促し、create_command が空であることを確かめる"}}
    def test_missing_modelfile_asks_for_export(self):
        with tempfile.TemporaryDirectory() as d:
            missing = os.path.join(d, "Modelfile")  # 作らない
            res = m.runtime_install(missing, search_path=d)
        self.assertEqual(res["create_command"], "")
        self.assertIn("書き出し", res["hint"])

    # {"責務":{"test_create_command_contains_modelfile_path":"create_command に Modelfile のパスが入り、ollama create の形であることを確かめる"}}
    def test_create_command_contains_modelfile_path(self):
        with tempfile.TemporaryDirectory() as d:
            modelfile = os.path.join(d, "Modelfile")
            with open(modelfile, "w", encoding="utf-8") as f:
                f.write("FROM ./model.gguf\n")
            res = m.runtime_install_op({"op": "runtime_install", "modelfile": modelfile, "search_path": d})
        self.assertTrue(res["create_command"].startswith("ollama create "))
        self.assertIn(" -f ", res["create_command"])
        self.assertIn(os.path.abspath(modelfile), res["create_command"])


if __name__ == "__main__":
    unittest.main()
