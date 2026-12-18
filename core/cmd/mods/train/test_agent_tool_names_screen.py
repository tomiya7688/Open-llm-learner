#!/usr/bin/env python3
# エージェントの画面に道具の名前を出す接続（W13）の試験。道具の一覧が agent_tools の op で返り、画面の取得の経路に繋がっていることを確かめる。
# {"責務":{"module":"agent_tools の一覧が serve_main の POST /ops/agent_tools で返り、gui/agent/app.js がその一覧を画面の道具にすることを確かめる"},
#  "処理":["agent.agent_tools_op が組み込みの道具と固定の道具の名前を返すことを確かめる","trainer.OPS と serve_main の許可リストに agent_tools があることを確かめる","配信を起こし、POST /ops/agent_tools の応答に道具の名前が入ることを確かめる","app.js が agent_tools を呼び、応答の名前を applyToolNames で画面に出すことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く","ネットワーク":"ループバックのポートを開く"}}
import http.client
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path

import agent
import ngram
import package
import serve_main
import trainer

TOKEN = "t" * 16
APP_JS = Path(__file__).resolve().parents[4] / "gui" / "agent" / "app.js"


class AgentToolNamesScreenTest(unittest.TestCase):
    # {"責務":{"AgentToolNamesScreenTest":"道具の名前が画面の一覧まで届く経路を確かめる"},"処理":["クラスで一度だけ配信を起こす"],"引数":[],"戻り値":[],"副作用":{}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"N-gram の成果物を含むパッケージを作り、配信を一度だけ起こす"},"処理":["一時フォルダに学習データと成果物を作る","パッケージを作り serve_main の配信を起こす"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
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
        # {"責務":{"tearDownClass":"配信を止め、一時フォルダを消す"},"処理":["サーバーを止める","一時フォルダを消す"],"引数":[],"戻り値":[]}
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def test_op_lists_builtin_and_fixed_tool_names(self):
        # {"責務":{"test_op_lists_builtin_and_fixed_tool_names":"agent_tools_op が道具の名前を重複なく返し、組み込みと固定の名前を含むことを確かめる"},"処理":["agent_tools_op を呼ぶ","組み込みの名前と固定の名前が入ることを見る","重複が無いことを見る"],"引数":[],"戻り値":[]}
        names = agent.agent_tools_op({})["tools"]
        for name in list(agent.TOOLS) + list(agent.SCREEN_FIXED_TOOLS):
            self.assertIn(name, names)
        self.assertEqual(len(names), len(set(names)))
        self.assertIn("ngram_generate", names)
        self.assertIn("bm25_search", names)

    def test_op_is_registered_in_trainer_and_screen_allowlist(self):
        # {"責務":{"test_op_is_registered_in_trainer_and_screen_allowlist":"agent_tools が trainer.OPS と serve_main の許可リストに入っていることを確かめる"},"処理":["trainer.OPS の対応を見る","LEARN_OPS の中を見る"],"引数":[],"戻り値":[]}
        self.assertIs(trainer.OPS["agent_tools"], agent.agent_tools_op)
        self.assertIn("agent_tools", serve_main.LEARN_OPS)

    def test_screen_request_returns_names_that_reach_the_checkboxes(self):
        # {"責務":{"test_screen_request_returns_names_that_reach_the_checkboxes":"配信を通した POST /ops/agent_tools の応答に道具の名前が入り、app.js がそれを画面に出す経路にあることを確かめる"},"処理":["POST /ops/agent_tools を送る","応答の tools に組み込みの名前が入ることを見る","app.js が agent_tools を呼び applyToolNames へ渡すことを見る"],"引数":[],"戻り値":[]}
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        try:
            conn.request("POST", "/ops/agent_tools", body=b"{}", headers={
                "Content-Type": "application/json", "Authorization": f"Bearer {TOKEN}"})
            resp = conn.getresponse()
            self.assertEqual(resp.status, 200)
            doc = json.loads(resp.read().decode("utf-8") or "{}")
        finally:
            conn.close()
        names = doc["result"]["tools"]
        self.assertIn("txt2img_request", names)
        self.assertIn("judgment_check", names)
        src = APP_JS.read_text(encoding="utf-8")
        self.assertIn('callOp("agent_tools", {})', src)
        self.assertIn("applyToolNames(names)", src)
        self.assertIn("t.label", src)  # 名前だけの道具も、ラベルとして画面に出る


if __name__ == "__main__":
    unittest.main()
