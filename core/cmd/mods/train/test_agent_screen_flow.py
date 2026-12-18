#!/usr/bin/env python3
# エージェントの画面から道具を一つ呼び、結果が画面に返る流れの試験（W8）。
# {"責務":{"module":"POST /ops/agent_run が許可され、道具の呼出しと観察が応答の steps に入ることを確かめる"},
#  "処理":["N-gram の成果物を含むパッケージを一時に作り、serve_main の配信を起こす","生成だけを固定応答にして、道具 ngram_generate の呼出しを一回含める","POST /ops/agent_run の応答の status・steps の形を確かめる","許可リストに agent_run があることと、無い名前が 404 になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":"一時フォルダに書く。ループバックのポートを開く"}
import http.client
import json
import os
import tempfile
import threading
import unittest
from unittest import mock

import ngram
import package
import serve_main

TOKEN = "t" * 16


class AgentScreenFlowTest(unittest.TestCase):
    # {"責務":{"AgentScreenFlowTest":"エージェントの画面から道具を呼ぶ流れの試験"},"処理":["クラスで一度だけ配信を起こす"],"引数":{},"戻り値":{},"副作用":{}}

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
        model = os.path.join(cls.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
        pkg = os.path.join(cls.tmp.name, "pkg")
        os.makedirs(pkg)
        package.package_build({"out_dir": pkg, "roles": {"conversation": model}})
        cls.srv = serve_main.build_server("package", pkg, "127.0.0.1", 0, token=TOKEN)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def post(self, name, req):
        # {"責務":{"post":"POST /ops/<name> を Bearer 付きで送り、状態と JSON の応答を返す"},"引数":{"name":"op の名前","req":"要求の辞書"},"戻り値":{"status":"HTTP の状態","doc":"応答の辞書"}}
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        try:
            body = json.dumps(req).encode("utf-8")
            conn.request("POST", f"/ops/{name}", body=body, headers={
                "Content-Type": "application/json", "Authorization": f"Bearer {TOKEN}"})
            resp = conn.getresponse()
            return resp.status, json.loads(resp.read().decode("utf-8") or "{}")
        finally:
            conn.close()

    def test_tool_call_result_reaches_screen_response(self):
        # {"責務":{"test_tool_call_result_reaches_screen_response":"道具 ngram_generate を一回呼び、その観察と答えが応答の steps に返ることを確かめる"},"処理":["生成を、行動・観察用の生成・最後の FINAL の順に固定する","tools に ngram_generate だけを指定して POST する","応答の status が final で steps の形を確かめる"]}
        # 行動を決める生成（プロンプトが GOAL で始まる）は順に固定し、道具の生成（ngram_generate）は観察の文字を返す
        flow = [
            'ACTION: {"tool": "ngram_generate", "args": {"prompt": "abc"}}\n',
            "FINAL: done\n",
        ]

        def fake_generate(req):
            if req.get("prompt", "").startswith("GOAL:"):
                return {"text": flow.pop(0)}
            return {"text": "OBS-TEXT"}

        with mock.patch.object(ngram, "ngram_generate", side_effect=fake_generate):
            status, doc = self.post("agent_run", {
                "goal": "abc を続けて", "model_dir": os.path.join(self.tmp.name, "m"),
                "max_steps": 4, "tools": ["ngram_generate"]})
        self.assertEqual(status, 200, doc)
        result = doc["result"]
        self.assertEqual(result["status"], "final")
        self.assertEqual(result["answer"], "done")
        self.assertEqual(len(result["steps"]), 2)
        self.assertEqual(result["steps"][0]["kind"], "action")
        self.assertIn("ngram_generate", result["steps"][0]["action"])
        self.assertIn("OBS-TEXT", result["steps"][0]["observation"])
        self.assertEqual(result["steps"][1]["kind"], "final")

    def test_agent_run_is_allowed_and_unknown_op_is_refused(self):
        # {"責務":{"test_agent_run_is_allowed_and_unknown_op_is_refused":"agent_run が許可リストにあり、許可されていない名前は 404 になることを確かめる"},"処理":["LEARN_OPS の中を見る","未知の op を POST して 404 を確かめる"]}
        self.assertIn("agent_run", serve_main.LEARN_OPS)
        status, _ = self.post("no_such_agent_op", {})
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
