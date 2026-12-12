# 学習画面の成果物フォルダの探索・削除（U553）の試験。純粋な処理と、POST /ops/artifact_* の入口を確かめる。
import http.client
import json
import os
import tempfile
import threading
import unittest

import learn_files
import ngram
import serve_main

TOKEN = "t" * 16


# {"責務":{"mkdirs":"root の下に名前のフォルダを作り、指定のファイルを置く"},"引数":{"root":"置き場","name":"フォルダ名","files":"ファイル名の列"},"戻り値":{"path":"作ったフォルダ"}}
def mkdirs(root, name, files=()):
    path = os.path.join(root, name)
    os.makedirs(path)
    for f in files:
        with open(os.path.join(path, f), "w", encoding="utf-8") as fh:
            fh.write("x" * 10)
    return path


class LearnFilesPureTest(unittest.TestCase):
    # {"責務":{"LearnFilesPureTest":"一覧・削除の純粋な処理の試験（フォルダの外への拒否・確認なしの拒否を含む）"},"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.join(self.tmp.name, "models")
        os.makedirs(self.root)
        mkdirs(self.root, "a-pkg", ["package.json"])
        mkdirs(self.root, "b-ckpt", ["checkpoint.pt"])
        mkdirs(self.root, "c-plain")
        with open(os.path.join(self.root, "file.txt"), "w") as f:
            f.write("not a dir")
        self.outside = mkdirs(self.tmp.name, "outside", ["keep.txt"])

    def test_list_kinds_sizes_sorted_and_skips_files(self):
        r = learn_files.list_artifacts({"root": self.root})
        self.assertEqual([e["name"] for e in r["entries"]], ["a-pkg", "b-ckpt", "c-plain"])
        self.assertEqual([e["kind"] for e in r["entries"]], ["package", "checkpoint", "folder"])
        self.assertEqual(r["entries"][0]["size_bytes"], 10)
        self.assertTrue(r["entries"][1]["has_checkpoint"])
        self.assertFalse(r["truncated"])

    def test_list_rejects_bad_root(self):
        for root in (None, "", "  ", 3, os.path.join(self.tmp.name, "none")):
            with self.assertRaises(learn_files.LearnFilesError):
                learn_files.list_artifacts({"root": root})

    def test_delete_without_confirm_never_deletes(self):
        for confirm in (None, False, "true", 1, "yes"):
            req = {"root": self.root, "name": "a-pkg"}
            if confirm is not None:
                req["confirm"] = confirm
            with self.assertRaises(learn_files.LearnFilesError) as cm:
                learn_files.delete_artifact(req)
            self.assertIn("確認", str(cm.exception))
        self.assertTrue(os.path.isdir(os.path.join(self.root, "a-pkg")))

    def test_delete_inside_root(self):
        r = learn_files.delete_artifact({"root": self.root, "name": " a-pkg ", "confirm": True})
        self.assertEqual(r, {"deleted": "a-pkg", "freed_bytes": 10})
        self.assertFalse(os.path.exists(os.path.join(self.root, "a-pkg")))
        self.assertTrue(os.path.isdir(os.path.join(self.root, "b-ckpt")))

    def test_empty_name_is_rejected(self):
        for name in ("", "   ", None, 5):
            with self.assertRaises(learn_files.LearnFilesError):
                learn_files.delete_artifact({"root": self.root, "name": name, "confirm": True})
        self.assertEqual(len(os.listdir(self.root)), 4)

    def test_escaping_names_are_rejected(self):
        for name in ("..", ".", "../outside", "a-pkg/..", "a-pkg/x", self.outside, "/", "..\\outside", "C:x", "a\0b"):
            with self.assertRaises(learn_files.LearnFilesError, msg=name):
                learn_files.delete_artifact({"root": self.root, "name": name, "confirm": True})
        self.assertTrue(os.path.isfile(os.path.join(self.outside, "keep.txt")))
        self.assertEqual(len(os.listdir(self.root)), 4)

    def test_symlink_out_of_root_is_not_followed(self):
        link = os.path.join(self.root, "link")
        try:
            os.symlink(self.outside, link)
        except OSError:
            self.skipTest("シンボリックリンクを作れない環境です")
        with self.assertRaises(learn_files.LearnFilesError):
            learn_files.delete_artifact({"root": self.root, "name": "link", "confirm": True})
        self.assertTrue(os.path.isfile(os.path.join(self.outside, "keep.txt")))
        names = [e["name"] for e in learn_files.list_artifacts({"root": self.root})["entries"]]
        self.assertNotIn("link", names)

    def test_missing_target_and_file_target_are_rejected(self):
        for name in ("nothing", "file.txt"):
            with self.assertRaises(learn_files.LearnFilesError):
                learn_files.delete_artifact({"root": self.root, "name": name, "confirm": True})
        self.assertTrue(os.path.isfile(os.path.join(self.root, "file.txt")))


class LearnFilesEndpointTest(unittest.TestCase):
    # {"責務":{"LearnFilesEndpointTest":"POST /ops/artifact_list・artifact_delete の許可・400 の日本語の拒否・実際の削除の試験"},"引数":{},"戻り値":{},"副作用":{"通信":"ループバック","ファイル":"一時フォルダ"}}

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
        model = os.path.join(cls.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
        cls.srv = serve_main.build_server("ngram", model, "127.0.0.1", 0, token=TOKEN)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    # {"責務":{"post":"/ops/<名前> へ JSON を送り、状態と応答の辞書を返す"},"引数":{"name":"op の名前","req":"要求"},"戻り値":"(状態, 辞書)"}
    def post(self, name, req):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request("POST", "/ops/" + name, body=json.dumps(req).encode("utf-8"),
                         headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
            resp = conn.getresponse()
            return resp.status, json.loads(resp.read().decode("utf-8"))
        finally:
            conn.close()

    def test_ops_are_allowed_list_and_delete_work(self):
        self.assertIn("artifact_list", serve_main.LEARN_OPS)
        self.assertIn("artifact_delete", serve_main.LEARN_OPS)
        root = os.path.join(self.tmp.name, "r1")
        mkdirs(root, "x", ["package.json"])
        status, doc = self.post("artifact_list", {"root": root})
        self.assertEqual(status, 200)
        self.assertEqual(doc["result"]["entries"][0]["name"], "x")
        status, doc = self.post("artifact_delete", {"root": root, "name": "x", "confirm": True})
        self.assertEqual((status, doc["result"]["deleted"]), (200, "x"))
        self.assertEqual(os.listdir(root), [])

    def test_unconfirmed_empty_and_escaping_are_400_in_japanese(self):
        root = os.path.join(self.tmp.name, "r2")
        mkdirs(root, "y", ["a"])
        for req in ({"root": root, "name": "y"}, {"root": root, "name": "", "confirm": True}, {"root": root, "name": "..", "confirm": True}):
            status, doc = self.post("artifact_delete", req)
            self.assertEqual(status, 400)
            self.assertTrue(doc["error"])
        self.assertTrue(os.path.isdir(os.path.join(root, "y")))


if __name__ == "__main__":
    unittest.main()
