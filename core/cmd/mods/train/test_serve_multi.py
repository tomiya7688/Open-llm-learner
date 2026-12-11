# 複数の成果物の配信（U475）と /ops/train の段階応答（U478）の試験。
# {"責務":{"test_serve_multi":"起動引数の複数指定・名前での選択・重複の拒否と、EVENT 行の NDJSON での逐次返しを確かめる"},
#  "処理":["N-gram の成果物を二つ作り、build_server に一覧で渡す","model で選べること・省略時は先頭・未知の名前の 400・同名の拒否を確かめる","学習の op を差し替え、EVENT 行が学習の途中で届くことを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに成果物を書き、ループバックのポートを開く"}
import contextlib
import http.client
import io
import json
import os
import tempfile
import threading
import unittest

import img2txt
import ngram
import package
import serve_main
import trainer

TOKEN = "t" * 16


# {"責務":{"_make_pkg":"N-gram の会話モデルを入れたパッケージを作る"},"引数":{"root":"親フォルダ","name":"パッケージのフォルダ名","text":"学習の文章"},
#  "戻り値":{"path":"パッケージのフォルダ"},"副作用":{"ファイル":"root の下に書く"}}
def _make_pkg(root, name, text, with_image=False):
    data = os.path.join(root, name + ".txt")
    with open(data, "w", encoding="utf-8") as f:
        f.write(text)
    model = os.path.join(root, name + "_m")
    ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
    pkg = os.path.join(root, name)
    os.makedirs(pkg)
    roles = {"conversation": model}
    if with_image:  # 画像説明の役割を持つ成果物（選択の証拠に使う）
        rows = os.path.join(root, name + "_rows.json")
        with open(rows, "w", encoding="utf-8") as f:
            json.dump([{"pixels": [[0] * 8 for _ in range(8)], "text": "dark"}], f)
        img = os.path.join(root, name + "_img")
        img2txt.img2txt_train({"dataset": rows, "out_dir": img, "d_model": 8, "steps": 1})
        roles["image_describe"] = img
    package.package_build({"out_dir": pkg, "roles": roles})
    return pkg


class ServeMultiTest(unittest.TestCase):
    # {"責務":{"ServeMultiTest":"複数の成果物の選択の試験"},"処理":["クラスで二つの成果物と一つのサーバーを用意する"],"引数":{},"戻り値":{},"副作用":{}}

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.a = _make_pkg(cls.tmp.name, "alpha", "xyxy\n" * 30)
        cls.b = _make_pkg(cls.tmp.name, "beta", "xzxz\n" * 30, with_image=True)
        cls.srv = serve_main.build_server("package", [cls.a, cls.b], "127.0.0.1", 0, token=TOKEN)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def post(self, body, path="/package"):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        try:
            conn.request("POST", path, body=json.dumps(body), headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOKEN})
            resp = conn.getresponse()
            return resp.status, json.loads(resp.read())
        finally:
            conn.close()

    def gen(self, **extra):
        req = {"kind": "text", "text": "x", "max_new_tokens": 3, "temperature": 0, "seed": 0}
        req.update(extra)
        return self.post(req)

    def test_capabilities_lists_models_in_order(self):
        status, doc = self.post({"kind": "capabilities"})
        self.assertEqual(status, 200)
        self.assertEqual([m["id"] for m in doc["models"]], ["alpha", "beta"])

    def test_model_selects_and_default_is_first(self):
        # image_describe を持つのは beta だけ。model が無い時は先頭（alpha）なので 400、beta を選べば 200
        img = {"kind": "image_describe", "pixels": [[0] * 8 for _ in range(8)], "max_new_tokens": 2}
        self.assertEqual(self.post(img)[0], 400)
        self.assertEqual(self.post(dict(img, model="alpha"))[0], 400)
        status, doc = self.post(dict(img, model="beta"))
        self.assertEqual(status, 200)
        self.assertIsInstance(doc["text"], str)
        self.assertEqual(self.gen()[0], 200)
        self.assertEqual(self.gen(model="beta")[0], 200)

    def test_unknown_model_is_400(self):
        status, doc = self.gen(model="gamma")
        self.assertEqual(status, 400)
        self.assertIn("model", doc["error"])

    def test_duplicate_names_fail_at_startup(self):
        other = os.path.join(self.tmp.name, "sub")
        os.makedirs(other)
        dup = _make_pkg(other, "alpha", "cccc\n" * 30)
        with self.assertRaises(ValueError) as cm:
            serve_main.build_server("package", [self.a, dup])
        self.assertIn("alpha", str(cm.exception))
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = serve_main.main(["--kind", "package", "--model-dir", self.a, "--model-dir", dup])
        self.assertEqual(code, 2)
        self.assertIn("起動できません", err.getvalue())

    def test_parser_collects_repeated_model_dir(self):
        args = serve_main.build_parser().parse_args(["--kind", "package", "--model-dir", "x", "--model-dir", "y"])
        self.assertEqual(args.model_dir, ["x", "y"])

    def test_non_package_kind_rejects_multiple(self):
        with self.assertRaises(ValueError):
            serve_main.build_server("ngram", ["x", "y"])


class ServeOpsStreamTest(unittest.TestCase):
    # {"責務":{"ServeOpsStreamTest":"/ops/train の段階応答の試験"},"処理":["trainer.OPS['train'] を差し替えて EVENT 行の届き方を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        pkg = _make_pkg(self.tmp.name, "p", "abab\n" * 10)
        self.srv = serve_main.build_server("package", pkg, "127.0.0.1", 0, token=TOKEN)
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.orig = trainer.OPS["train"]

    def tearDown(self):
        trainer.OPS["train"] = self.orig
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def conn(self, body, token=TOKEN):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = "Bearer " + token
        c.request("POST", "/ops/train", body=json.dumps(body), headers=headers)
        return c, c.getresponse()

    def test_events_arrive_before_training_finishes(self):
        gate = threading.Event()
        seen = {}

        def fake(req):
            seen["req"] = dict(req)
            print("EVENT: " + json.dumps({"name": "step", "data": {"step": 1}}), flush=True)
            print("ordinary output", flush=True)  # EVENT 以外の行は流さない
            if not gate.wait(20):  # クライアントが一行目を読むまで学習を終えない
                raise RuntimeError("一行目が学習の途中で届かなかった")
            print("EVENT: " + json.dumps({"name": "step", "data": {"step": 2}}), flush=True)
            return {"perplexity": 2.0}

        trainer.OPS["train"] = fake
        c, resp = self.conn({"stream": True, "dataset": "d"})
        try:
            self.assertEqual(resp.status, 200)
            self.assertTrue(resp.getheader("Content-Type").startswith("application/x-ndjson"))
            first = json.loads(resp.readline())
            self.assertEqual(first, {"event": {"name": "step", "data": {"step": 1}}})
            gate.set()
            rest = [json.loads(x) for x in resp.read().decode("utf-8").splitlines() if x.strip()]
        finally:
            c.close()
        self.assertEqual(rest[0], {"event": {"name": "step", "data": {"step": 2}}})
        self.assertEqual(rest[-1], {"done": True, "result": {"perplexity": 2.0}})
        self.assertEqual(len(rest), 2)
        self.assertNotIn("stream", seen["req"])  # op には stream を渡さない

    def test_non_stream_keeps_the_batched_reply(self):
        def fake(req):
            print("EVENT: " + json.dumps({"name": "step", "data": 1}), flush=True)
            return {"ok": 1}

        trainer.OPS["train"] = fake
        c, resp = self.conn({"dataset": "d"})
        try:
            self.assertEqual(resp.status, 200)
            self.assertEqual(json.loads(resp.read()), {"result": {"ok": 1}, "events": [{"name": "step", "data": 1}]})
        finally:
            c.close()

    def test_input_error_before_first_event_is_400(self):
        c, resp = self.conn({"stream": True})  # dataset 等が無い（実際の op の検査）
        try:
            self.assertEqual(resp.status, 400)
            self.assertIn("error", json.loads(resp.read()))
        finally:
            c.close()

    def test_failure_after_events_is_an_error_line(self):
        def fake(req):
            print("EVENT: " + json.dumps({"name": "step", "data": 1}), flush=True)
            raise RuntimeError("壊れた")

        trainer.OPS["train"] = fake
        c, resp = self.conn({"stream": True})
        try:
            self.assertEqual(resp.status, 200)
            lines = [json.loads(x) for x in resp.read().decode("utf-8").splitlines() if x.strip()]
        finally:
            c.close()
        self.assertEqual(lines[0]["event"]["name"], "step")
        self.assertIn("壊れた", lines[-1]["error"])

    def test_auth_and_allowlist_unchanged_and_bad_stream_flag(self):
        c, resp = self.conn({"stream": True}, token=None)
        self.assertEqual(resp.status, 401)
        c.close()
        c, resp = self.conn({"stream": "yes"})
        self.assertEqual(resp.status, 400)
        c.close()
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        c.request("POST", "/ops/export", body=b"{}", headers={"Authorization": "Bearer " + TOKEN})
        self.assertEqual(c.getresponse().status, 404)
        c.close()


class LineSinkTest(unittest.TestCase):
    def test_splits_lines_and_flushes_remainder(self):
        got = []
        sink = serve_main.LineSink(got.append)
        sink.write("a\nb")
        sink.write("c\n")
        sink.write("tail")
        self.assertEqual(got, ["a", "bc"])
        sink.flush()
        self.assertEqual(got, ["a", "bc", "tail"])

    def test_parse_event_line(self):
        self.assertEqual(serve_main.parse_event_line('EVENT: {"name":"x"}'), {"name": "x"})
        self.assertIsNone(serve_main.parse_event_line("EVENT: {bad"))
        self.assertIsNone(serve_main.parse_event_line("RESULT: {}"))


if __name__ == "__main__":
    unittest.main()
