"""導入機の入口コマンドの試験。模擬サーバーだけを使い、外部通信はしない。

実行: python3 -m unittest discover -s tools/strata_adapter -v
"""

import contextlib
import io
import json
import os
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer

import cli
from test_strata_client import _FakeStrata


class CliTest(unittest.TestCase):
    """入口コマンドの試験。"""

    # {"責務":{"setUpClass":"模擬サーバーを起動する"},"処理":["空きポートで起動する"],"引数":{"cls":"試験クラス"},"戻り値":{}}
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _FakeStrata)
        cls.server.last_request = None
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    # {"責務":{"tearDownClass":"模擬サーバーを止める"},"処理":["停止する"],"引数":{"cls":"試験クラス"},"戻り値":{}}
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    # {"責務":{"_run":"コマンドを実行し、終了コードと標準出力を返す"},"処理":["標準出力を捕まえて実行する"],
    #  "引数":{"self":"試験","argv":"引数の一覧"},"戻り値":{"code":"終了コード","out":"標準出力"}}
    def _run(self, argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            code = cli.main(argv)
        return code, buf.getvalue()

    # {"責務":{"test_status_shows_health_and_models":"状態とモデル一覧が表示されることを確かめる"},
    #  "処理":["statusを実行する","終了コードと表示を確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_status_shows_health_and_models(self):
        code, out = self._run(["status", "--url", self.url])
        self.assertEqual(code, 0)
        self.assertIn("ok", out)
        self.assertIn("モデル: strata", out)

    # {"責務":{"test_chat_prints_text":"生成された本文が表示されることを確かめる"},
    #  "処理":["chatを実行する","本文の表示を確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_chat_prints_text(self):
        code, out = self._run(["chat", "hi", "--url", self.url, "--max-tokens", "8"])
        self.assertEqual(code, 0)
        self.assertIn("こんにちは", out)

    # {"責務":{"test_empty_reply_gives_guidance":"本文が空の時、上限を上げる案内を出して終了コード1になることを確かめる"},
    #  "処理":["本文が空になる要求でchatを実行する","終了コード1と案内の文言を確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_empty_reply_gives_guidance(self):
        err = io.StringIO()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
            code = cli.main(["chat", "empty", "--url", self.url, "--max-tokens", "8"])
        self.assertEqual(code, 1)
        self.assertIn("--max-tokens", err.getvalue())
        self.assertEqual(buf.getvalue(), "", "空の本文を標準出力に出してはいけません")

    # {"責務":{"test_status_fails_cleanly_when_down":"Strataが起動していない時に終了コード1で止まることを確かめる"},
    #  "処理":["閉じた接続先でstatusを実行する","終了コード1を確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_capabilities_lists_three_endpoints(self):
        # 能力の一覧は設計どおり3件で、接続せずに表示できる
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["capabilities"])
        self.assertEqual(code, 0)
        names = [c["name"] for c in json.loads(buf.getvalue())]
        self.assertEqual(names, ["model.text.generate", "runtime.health", "runtime.models"])

    def test_register_model_writes_registry_without_secrets(self):
        # 公開されているモデルは登録簿に入り、APIキーは書かれない
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "registry.json")
            code, out = self._run(["register-model", "strata", "--registry", path, "--url", self.url])
            self.assertEqual(code, 0)
            self.assertIn("strata", out)
            with open(path, encoding="utf-8") as f:
                self.assertEqual(json.load(f), {"models": ["strata"]})

    def test_register_unknown_model_is_refused(self):
        # 公開されていないモデルは登録せず、終了コード 1
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "registry.json")
            code, _ = self._run(["register-model", "nope", "--registry", path, "--url", self.url])
            self.assertEqual(code, 1)
            self.assertFalse(os.path.exists(path))

    def test_status_fails_cleanly_when_down(self):
        probe = ThreadingHTTPServer(("127.0.0.1", 0), _FakeStrata)
        port = probe.server_address[1]
        probe.server_close()
        code, _ = self._run(["status", "--url", f"http://127.0.0.1:{port}"])
        self.assertEqual(code, 1)

    # {"責務":{"test_preset_install_plan_only":"取得をしない既定では計画だけを表示することを確かめる"},
    #  "処理":["ライセンス付きプリセットを作る","preset-installを既定で実行する","保存先が作られていないことを確かめる"],
    #  "引数":{"self":"試験"},"戻り値":{}}
    def test_preset_install_plan_only(self):
        preset = {"format": "open-llm-learner.model-preset", "format_version": 1, "id": "t", "name": "t",
                  "recipe": "r", "defaults": {},
                  "base_model": {"name": "m", "source": self.url + "/m.gguf", "license": "MIT"}}
        with tempfile.TemporaryDirectory() as d:
            ppath = os.path.join(d, "p.json")
            with open(ppath, "w", encoding="utf-8") as f:
                json.dump(preset, f)
            dest = os.path.join(d, "models")
            code, out = self._run(["preset-install", ppath, "--dest", dest])
            self.assertEqual(code, 0)
            self.assertIn("MIT", out)
            self.assertFalse(os.path.exists(dest))


if __name__ == "__main__":
    unittest.main()
