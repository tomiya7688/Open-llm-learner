# 配信を止めずに成果物の一覧を入れ替える（reload_packages。U502）の試験。
# {"責務":{"module":"入れ替えで一覧が変わること、途中で一つでも読めなければ古い一覧が残ること、入れ替え後も配信が動くことを確かめる"},"引数":{},"戻り値":{}}
import json
import os
import shutil
import tempfile
import threading
import unittest
import urllib.request

import ngram
import package
import serve_main


# {"責務":{"_names":"POST /package の capabilities から models の名前の一覧を返す"},"引数":{"port":"ポート"},"戻り値":"名前の一覧"}
def _names(port):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/package", data=b'{"kind":"capabilities"}', method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return [m["id"] for m in json.loads(r.read())["models"]]


class ReloadTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = self.tmp.name
        corpus = os.path.join(root, "corpus.txt")
        with open(corpus, "w", encoding="utf-8") as f:
            f.write("the team scored a goal\n")
        conv = os.path.join(root, "conv")
        ngram.ngram_train({"dataset": corpus, "out_dir": conv, "order": 3, "k": 0.1})
        self.dirs = {}
        for name in ["a", "b", "c"]:
            self.dirs[name] = os.path.join(root, name)
            package.package_build({"out_dir": self.dirs[name], "roles": {"conversation": conv}})
        self.server = serve_main.build_server("package", [self.dirs["a"], self.dirs["b"]])
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def test_reload_replaces_list_while_serving(self):
        # 新しい一覧に入れ替わり、配信は続く
        self.assertEqual(_names(self.port), ["a", "b"])
        self.assertEqual(self.server.reload_packages([self.dirs["c"], self.dirs["a"]]), ["c", "a"])
        self.assertEqual(_names(self.port), ["c", "a"])

    def test_failed_reload_keeps_old_list(self):
        # 二つ目が読めない入れ替えは失敗し、古い一覧のまま残る
        broken = os.path.join(self.tmp.name, "broken")
        os.makedirs(broken)
        with self.assertRaises(ValueError):
            self.server.reload_packages([self.dirs["c"], broken])
        self.assertEqual(_names(self.port), ["a", "b"])

    def test_duplicate_or_empty_reload_keeps_old_list(self):
        # 重複・空の一覧も拒否され、古い一覧が残る
        for bad in ([self.dirs["a"], self.dirs["a"]], []):
            with self.assertRaises(ValueError):
                self.server.reload_packages(bad)
        self.assertEqual(_names(self.port), ["a", "b"])

    def test_reload_without_args_rereads_same_dirs_and_detects_removal(self):
        # 引数なしは同じフォルダの読み直し。成果物が消えていれば失敗して古い一覧が残る
        self.assertEqual(self.server.reload_packages(), ["a", "b"])
        shutil.rmtree(self.dirs["b"])
        with self.assertRaises(ValueError):
            self.server.reload_packages()
        self.assertEqual(_names(self.port), ["a", "b"])


if __name__ == "__main__":
    unittest.main()
