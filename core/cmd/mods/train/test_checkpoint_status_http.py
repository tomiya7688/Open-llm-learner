#!/usr/bin/env python3
# checkpoint_status を、実際に 127.0.0.1 で起動した serve_main の HTTP 経由で往復させて試験する（Z121）。偽の応答器ではなく、ループバックの一時サーバーで POST /ops/checkpoint_status の入出力を確かめ、終了後は必ず停止する。
# {"責務":{"CheckpointStatusHttpTest":"実サーバーの POST /ops/checkpoint_status が件数・容量・上限・消す候補を正しく返し、不正な入力は 400 で返り、停止後は接続を受けないこと"},"処理":["一時フォルダにチェックポイントの偽ファイルを並べ、パッケージを作って serve_main.build_server で 127.0.0.1 の空きポートに起動する","POST /ops/checkpoint_status を送り、応答の件数・合計容量・消す候補を確かめる","不正な入力は 400 になることを確かめる","別に起動したサーバーを止め、接続が拒まれることを確かめる","tearDownClass でサーバーを止め、スレッドの終了を待ち、一時フォルダを消す"],"副作用":{"通信":"127.0.0.1 のループバックだけ。外部のネットワークは使わない","ファイル":"一時フォルダに書く（終了時に消える）。チェックポイントのファイルは読むだけで消さない"}}
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ngram  # noqa: E402
import package  # noqa: E402
import serve_main  # noqa: E402


class CheckpointStatusHttpTest(unittest.TestCase):
    # {"責務":{"CheckpointStatusHttpTest":"実サーバーの checkpoint_status の HTTP 往復の試験"},"処理":["setUpClass で成果物とチェックポイントの一時フォルダを作り、サーバーを一度だけ起動する","tearDownClass でサーバーを止め、一時フォルダを消す"],"引数":[],"戻り値":[],"副作用":{"通信":"ループバックの一時サーバー","ファイル":"一時フォルダ"}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"パッケージを作り、チェックポイントの偽ファイルを置いて、127.0.0.1 の空きポートで serve_main を起動する"},"引数":[],"戻り値":[],"副作用":{"通信":"ループバックの一時サーバー","ファイル":"一時フォルダ"}}
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        corpus = root / "corpus.txt"
        corpus.write_text("the team scored a goal\nthe player won the match\nadd salt to the hot pan\n" * 30, encoding="utf-8")
        ngram_dir = root / "conv_ngram"
        ngram.ngram_train({"dataset": str(corpus), "out_dir": str(ngram_dir), "order": 3, "k": 0.1})
        cls.pkg = root / "pkg"
        package.package_build({"out_dir": str(cls.pkg), "roles": {"conversation": str(ngram_dir)}})
        # 学習の保存先。名前の合うチェックポイントを三つ、合わないファイルを一つ置く
        cls.out_dir = root / "run"
        cls.out_dir.mkdir()
        (cls.out_dir / "checkpoint-step100.pt").write_bytes(b"a" * 10)
        (cls.out_dir / "checkpoint-step200.pt").write_bytes(b"b" * 20)
        (cls.out_dir / "checkpoint.pt").write_bytes(b"c" * 30)
        (cls.out_dir / "notes.txt").write_bytes(b"x" * 5)  # 名前が合わないので数えない
        cls.server = serve_main.build_server("package", str(cls.pkg), "127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        # {"責務":{"tearDownClass":"サーバーを必ず止め、スレッドの終了を待ち、一時フォルダを消す"},"引数":[],"戻り値":[],"副作用":{"通信":"サーバーを閉じる","ファイル":"一時フォルダを消す"}}
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=10)
        cls.tmp.cleanup()

    def _post(self, body, port=None):
        # {"責務":{"_post":"POST /ops/checkpoint_status を送り、状態と本文の JSON を返す（4xx・5xx も本文を読んで返す）"},"引数":{"body":"要求の辞書","port":"送り先のポート（省略時は起動したサーバー）"},"戻り値":{"status":"HTTP の状態","doc":"本文の JSON"},"エラー":"接続の失敗は urllib の例外"}
        # 送り先は 127.0.0.1 だけ。エラーの状態も本文を読んで返す
        req = urllib.request.Request(f"http://127.0.0.1:{port or self.port}/ops/checkpoint_status",
                                     data=json.dumps(body).encode("utf-8"), method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return {"status": r.status, "doc": json.loads(r.read().decode("utf-8"))}
        except urllib.error.HTTPError as exc:
            return {"status": exc.code, "doc": json.loads(exc.read().decode("utf-8"))}

    def test_status_round_trip_counts_and_sizes(self):
        # {"責務":{"test_status_round_trip_counts_and_sizes":"件数と合計容量が実ファイルと一致し、上限なしでは消す候補が空であることを確かめる"},"引数":[],"戻り値":[],"エラー":"確かめられない時は AssertionError"}
        res = self._post({"out_dir": str(self.out_dir)})
        self.assertEqual(res["status"], 200)
        result = res["doc"]["result"]["result"]  # serve_main は {"result": 戻り値, "events": []} で返す
        self.assertEqual(result["count"], 3)
        self.assertEqual(result["total_bytes"], 60)  # 10 + 20 + 30。notes.txt は除く
        self.assertEqual(result["max_count"], 0)
        self.assertEqual(result["max_bytes"], 0)
        self.assertEqual(result["delete"], [])
        self.assertFalse(result["over"])

    def test_limit_returns_delete_candidates_without_deleting(self):
        # {"責務":{"test_limit_returns_delete_candidates_without_deleting":"上限を超える時、消す候補が返り、実ファイルは消えないことを確かめる"},"引数":[],"戻り値":[],"エラー":"確かめられない時は AssertionError"}
        res = self._post({"out_dir": str(self.out_dir), "max_count": 2})
        self.assertEqual(res["status"], 200)
        result = res["doc"]["result"]["result"]
        self.assertEqual(result["count"], 3)
        self.assertTrue(result["over"])
        self.assertGreaterEqual(len(result["delete"]), 1)
        for name in result["delete"]:
            self.assertTrue((self.out_dir / name).exists(), "読むだけの op なので消してはいけない")

    def test_invalid_input_returns_400(self):
        # {"責務":{"test_invalid_input_returns_400":"上限が負の時、サーバーは 400 と理由を返すことを確かめる"},"引数":[],"戻り値":[],"エラー":"確かめられない時は AssertionError"}
        res = self._post({"out_dir": str(self.out_dir), "max_count": -1})
        self.assertEqual(res["status"], 400)
        self.assertIn("error", res["doc"])

    def test_stopped_server_refuses_connections(self):
        # {"責務":{"test_stopped_server_refuses_connections":"別に起動した serve_main を止めた後、接続が拒まれることを確かめる"},"引数":[],"戻り値":[],"エラー":"止まらない時は AssertionError"}
        server = serve_main.build_server("package", str(self.pkg), "127.0.0.1", 0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        server.shutdown()  # 停止（後始末を必ず行う）
        server.server_close()
        thread.join(timeout=10)
        self.assertFalse(thread.is_alive())
        with self.assertRaises(OSError):
            self._post({"out_dir": str(self.out_dir)}, port=port)


if __name__ == "__main__":
    unittest.main()
