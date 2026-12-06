"""preset_install の試験。外部へは通信せず、ローカルの模擬サーバーだけを使う。

実行: python3 -m unittest discover -s tools/strata_adapter -v
"""

import hashlib
import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import preset_install as pi


def _preset(base=None):
    # 責務: 試験用のプリセットを作る。処理: 形式の項目を入れ、base_modelがあれば加える。
    p = {"format": "open-llm-learner.model-preset", "format_version": 1, "id": "t", "name": "t",
         "recipe": "r", "defaults": {}}
    if base is not None:
        p["base_model"] = base
    return p


class _Blob(BaseHTTPRequestHandler):
    """取得の試験用の模擬サーバー。"""

    # {"責務":{"do_GET":"固定の内容を返す"},"処理":["本文を返す"],"引数":{},"戻り値":{}}
    def do_GET(self):
        data = b"model-bytes"
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    # {"責務":{"log_message":"標準出力を抑える"},"処理":["何もしない"],"引数":{"format":"書式","args":"値"},"戻り値":{}}
    def log_message(self, format, *args):
        return


class PresetInstallTest(unittest.TestCase):
    """プリセット検査・計画・取得の試験。"""

    # {"責務":{"setUpClass":"模擬サーバーを起動する"},"処理":["空きポートで起動する"],"引数":{"cls":"試験クラス"},"戻り値":{}}
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _Blob)
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}/files/model.gguf"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    # {"責務":{"tearDownClass":"模擬サーバーを止める"},"処理":["停止する"],"引数":{"cls":"試験クラス"},"戻り値":{}}
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    # {"責務":{"_write_preset":"試験用プリセットを一時ファイルに書く"},"処理":["JSONで書く"],"引数":{"self":"試験","preset":"辞書"},"戻り値":{"path":"ファイルパス"}}
    def _write_preset(self, preset):
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(preset, f, ensure_ascii=False)
        self.addCleanup(os.remove, path)
        return path

    # {"責務":{"test_license_required":"base_modelのライセンスがない時に拒否されることを確かめる"},
    #  "処理":["ライセンスのないプリセットを読む","PresetErrorが出ることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_license_required(self):
        path = self._write_preset(_preset({"name": "m", "source": self.url}))
        with self.assertRaises(pi.PresetError):
            pi.load_preset(path)

    # {"責務":{"test_plan_and_notice":"取得先とライセンスが計画に入ることを確かめる"},
    #  "処理":["ライセンス付きのプリセットから計画を作る","名前・ライセンス・保存先を確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_plan_and_notice(self):
        base = {"name": "m", "source": self.url, "license": "Apache-2.0"}
        preset = pi.load_preset(self._write_preset(_preset(base)))
        plan = pi.install_plan(preset, "/tmp/unused-dest")
        self.assertEqual(plan["license"], "Apache-2.0")
        self.assertTrue(plan["targets"][0].endswith("model.gguf"))
        self.assertIn("Apache-2.0", pi.license_notice(plan))

    # {"責務":{"test_shards_make_one_target_each":"分割ファイルの取得元ごとに保存先が作られることを確かめる"},
    #  "処理":["2つのURLを持つプリセットから計画を作る","保存先が2件あり、ファイル名が一致することを確かめる"],
    #  "引数":{"self":"試験"},"戻り値":{}}
    def test_shards_make_one_target_each(self):
        base = {"name": "m", "source": [self.url, self.url.replace("model.gguf", "model-2.gguf")], "license": "MIT"}
        preset = pi.load_preset(self._write_preset(_preset(base)))
        plan = pi.install_plan(preset, "/tmp/unused-dest")
        self.assertEqual(len(plan["targets"]), 2)
        self.assertTrue(plan["targets"][1].endswith("model-2.gguf"))

    # {"責務":{"test_empty_source_list_is_rejected"},"処理":["空の配列のプリセットを読む","PresetErrorが出ることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_empty_source_list_is_rejected(self):
        path = self._write_preset(_preset({"name": "m", "source": [], "license": "MIT"}))
        with self.assertRaises(pi.PresetError):
            pi.load_preset(path)

    # {"責務":{"test_no_base_model_means_no_plan":"基底モデルがない時は取得計画がないことを確かめる"},
    #  "処理":["基底モデルのないプリセットから計画を作る","Noneになることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_no_base_model_means_no_plan(self):
        preset = pi.load_preset(self._write_preset(_preset()))
        self.assertIsNone(pi.install_plan(preset, "/tmp/unused-dest"))

    # {"責務":{"test_fetch_downloads_file":"模擬サーバーから保存先へ取得できることを確かめる"},
    #  "処理":["一時ディレクトリへ取得する","中身が一致することを確かめる","一時ファイルが残らないことを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_fetch_downloads_file(self):
        with tempfile.TemporaryDirectory() as d:
            target = os.path.join(d, "sub", "model.gguf")
            pi.fetch(self.url, target)
            with open(target, "rb") as f:
                self.assertEqual(f.read(), b"model-bytes")
            self.assertFalse(os.path.exists(target + ".part"))

    # {"責務":{"test_fetch_refuses_overwrite":"既存のファイルを上書きしないことを確かめる"},
    #  "処理":["既にあるファイルを指定する","PresetErrorが出て中身が変わらないことを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_fetch_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            target = os.path.join(d, "model.gguf")
            with open(target, "wb") as f:
                f.write(b"keep")
            with self.assertRaises(pi.PresetError):
                pi.fetch(self.url, target)
            with open(target, "rb") as f:
                self.assertEqual(f.read(), b"keep")

    # {"責務":{"test_main_downloads_all_shards":"--download で分割ファイルがすべて保存されることを確かめる"},
    #  "処理":["2つのURLのプリセットを作る","--downloadで実行する","両方のファイルが保存されたことを確かめる"],
    #  "引数":{"self":"試験"},"戻り値":{}}
    def test_main_downloads_all_shards(self):
        base = {"name": "m", "source": [self.url, self.url.replace("model.gguf", "model-2.gguf")], "license": "MIT"}
        ppath = self._write_preset(_preset(base))
        with tempfile.TemporaryDirectory() as d:
            import io, contextlib
            with contextlib.redirect_stdout(io.StringIO()):
                code = pi.main([ppath, "--dest", d, "--download"])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(os.path.join(d, "model.gguf")))
            self.assertTrue(os.path.exists(os.path.join(d, "model-2.gguf")))

    # {"責務":{"test_fetch_refuses_other_schemes":"http・https以外の取得元を拒否することを確かめる"},
    #  "処理":["file形式の取得元を指定する","PresetErrorが出ることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    # {"責務":{"test_fetch_accepts_matching_sha256":"期待するSHA-256と一致すれば、取得が完了することを確かめる"},
    #  "処理":["模擬サーバーの内容のSHA-256を求める","その値を期待値にして取得する","保存された内容を確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_fetch_accepts_matching_sha256(self):
        expected = hashlib.sha256(b"model-bytes").hexdigest()
        with tempfile.TemporaryDirectory() as d:
            target = os.path.join(d, "model.gguf")
            pi.fetch(self.url, target, expected_sha256=expected)
            with open(target, "rb") as f:
                self.assertEqual(f.read(), b"model-bytes")

    # {"責務":{"test_fetch_rejects_wrong_sha256":"期待と違えば失敗し、途中ファイルを残さないことを確かめる"},
    #  "処理":["違う値を期待して取得する","PresetErrorが出る","保存先も途中ファイルも残らないことを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_fetch_rejects_wrong_sha256(self):
        with tempfile.TemporaryDirectory() as d:
            target = os.path.join(d, "model.gguf")
            with self.assertRaises(pi.PresetError):
                pi.fetch(self.url, target, expected_sha256="0" * 64)
            self.assertFalse(os.path.exists(target))
            self.assertFalse(os.path.exists(target + ".part"))

    # {"責務":{"test_hashes_list_shapes":"sha256の書き方（無い・1件・配列・件数違い）を確かめる"},
    #  "処理":["各形の値で関数を呼ぶ","期待する結果か、エラーになるかを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_hashes_list_shapes(self):
        one, two = ["https://a/x.gguf"], ["https://a/1.gguf", "https://a/2.gguf"]
        self.assertEqual(pi.hashes_list({}, one), [None])
        self.assertEqual(pi.hashes_list({"sha256": "AB" * 32}, one), ["ab" * 32])
        self.assertEqual(pi.hashes_list({"sha256": ["aa", "bb"]}, two), ["aa", "bb"])
        with self.assertRaises(pi.PresetError):
            pi.hashes_list({"sha256": "aa"}, two)
        with self.assertRaises(pi.PresetError):
            pi.hashes_list({"sha256": ["aa"]}, two)

    # {"責務":{"test_plan_carries_hashes":"計画に、取得元と同じ順のSHA-256が入ることを確かめる"},
    #  "処理":["分割のプリセットで計画を作る","sha256の一覧が取得元と同じ件数で入ることを確かめる"],"引数":{"self":"試験"},"戻り値":{}}
    def test_plan_carries_hashes(self):
        base = {"name": "n", "source": ["https://a/1.gguf", "https://a/2.gguf"], "license": "MIT",
                "sha256": ["aa", "bb"]}
        plan = pi.install_plan(_preset(base), "/tmp/x")
        self.assertEqual(plan["sha256"], ["aa", "bb"])

    def test_fetch_refuses_other_schemes(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(pi.PresetError):
                pi.fetch("file:///etc/hosts", os.path.join(d, "x"))


if __name__ == "__main__":
    unittest.main()
