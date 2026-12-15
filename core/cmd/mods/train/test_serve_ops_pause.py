# 学習画面の許可リストへの一時停止と再開の追加（U1319）の試験。pause・resume が許可され、未知の名前が拒否され、既存の名前が残ることを確かめる。
# {"責務":{"test_serve_ops_pause":"LEARN_OPS の許可リストと POST /ops/<名前> の拒否を確かめる"},
#  "処理":["N-gram のパッケージを一時に作り、ループバックのサーバーを起こす","許可リストに pause と resume があることを確かめる","未知の名前は 404 で拒否されることを確かめる","既存の許可リストの名前が全て残っていることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダだけ"}}
import http.client
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ngram  # noqa: E402
import package  # noqa: E402
import serve_main  # noqa: E402

TOKEN = "t" * 16

# 許可リストの既存の名前（U1319 の前の 15 件）。これらは残っていなければならない
EXISTING_OPS = ("train", "evaluate", "package_describe", "profile_defaults", "preset_list", "package_run",
                "auto_tune", "artifact_list", "artifact_delete", "env_setup", "profile_save", "profile_load",
                "artifact_delete_file", "bundle_export", "bundle_import")


class ServeOpsPauseTest(unittest.TestCase):
    # {"責務":{"ServeOpsPauseTest":"許可リストに一時停止と再開を足したこと、未知の名前の拒否、既存の名前の維持を確かめる"},"処理":["クラスで一度だけサーバーを起こす"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"N-gram のパッケージを作り、ループバックのサーバーを起こす"},"処理":["データと成果物を一時フォルダに作る","パッケージを作り build_server で起こす"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダ"}}
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
        model = os.path.join(cls.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
        cls.pkg = os.path.join(cls.tmp.name, "pkg")
        os.makedirs(cls.pkg)
        package.package_build({"out_dir": cls.pkg, "roles": {"conversation": model}})
        cls.srv = serve_main.build_server("package", cls.pkg, "127.0.0.1", 0, token=TOKEN)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        # {"責務":{"tearDownClass":"サーバーを止め、一時フォルダを消す"},"処理":["shutdown と server_close を呼ぶ","一時フォルダを消す"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを消す"}}
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    # {"責務":{"post":"/ops/<名前> へ JSON を送り、状態と応答の辞書を返す"},"引数":{"name":"op の名前","req":"要求の辞書"},"戻り値":"(状態, 辞書)","副作用":{"通信":"ループバックへ送る"}}
    def post(self, name, req):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request("POST", "/ops/" + name, body=json.dumps(req).encode("utf-8"),
                         headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
            resp = conn.getresponse()
            return resp.status, json.loads(resp.read().decode("utf-8"))
        finally:
            conn.close()

    def test_pause_and_resume_are_in_allowed_list(self):
        # {"責務":{"test_pause_and_resume_are_in_allowed_list":"pause と resume が許可リストに入ることを確かめる"},"処理":["LEARN_OPS に両方の名前があるかを見る"],"引数":{},"戻り値":"なし","副作用":{}}
        self.assertIn("pause", serve_main.LEARN_OPS)
        self.assertIn("resume", serve_main.LEARN_OPS)

    def test_unknown_name_is_rejected(self):
        # {"責務":{"test_unknown_name_is_rejected":"許可リストに無い名前が 404 で拒否されることを確かめる"},"処理":["nope を POST し、404 と日本語の拒否を見る"],"引数":{},"戻り値":"なし","副作用":{}}
        self.assertNotIn("nope", serve_main.LEARN_OPS)
        status, doc = self.post("nope", {})
        self.assertEqual(status, 404)
        self.assertIn("許可されていない", doc["error"])

    def test_existing_allowed_names_are_kept(self):
        # {"責務":{"test_existing_allowed_names_are_kept":"既存の許可リストの名前が全て残っていることを確かめる"},"処理":["EXISTING_OPS の各名前が LEARN_OPS にあるかを見る"],"引数":{},"戻り値":"なし","副作用":{}}
        for name in EXISTING_OPS:
            self.assertIn(name, serve_main.LEARN_OPS, name)
        # 追加は pause・resume（U1319）、audit_view（U1404。読むだけ）、benchmark_history_read（U1408）、profile_export・profile_import（U1407）の六つ、補助機能の九つ（U1911）、回答の複数案の一つ（U2010）
        # 件数は後の回で増えるため固定せず、重複が無いことだけを確かめる（既存の名前の残存は上で確認済み）
        self.assertEqual(len(serve_main.LEARN_OPS), len(set(serve_main.LEARN_OPS)))
        self.assertIn("audit_view", serve_main.LEARN_OPS)
        self.assertIn("profile_export", serve_main.LEARN_OPS)
        self.assertIn("profile_import", serve_main.LEARN_OPS)


if __name__ == "__main__":
    unittest.main()
