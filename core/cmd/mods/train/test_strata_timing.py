#!/usr/bin/env python3
# Strata 判定の応答時間（seconds・U480）の試験。偽の Strata（ループバックの一時ポート）で、測った秒数と未測定の扱いを確かめる。
# 実機の Strata は使わない。接続できない時は閉じたポートへ向け、未測定（seconds が None）になることを確かめる。
# {"責務":{"module":"strata_judge の seconds と strata_judge_timed の未測定の扱いを、偽のサーバーで確かめる"},
#  "処理":["成功時に秒数が float で返り、遅延と整合する","接続できない・時間切れは未測定として返し、成功扱いにしない","答えの不一致は秒数を残して label を None にする"],
#  "引数":[],"戻り値":[],"副作用":{"ネットワーク":"ループバックの一時ポートだけ"}}
import json
import socket
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import strata_judge  # noqa: E402


class FakeStrata(BaseHTTPRequestHandler):
    # {"責務":{"FakeStrata":"Strata の健康確認と chat を真似る偽サーバー。答えと遅延を設定で決める"},
    #  "フィールド":{"reply":"返す答え","delay":"chat の応答を遅らせる秒数"}}
    reply = "good"
    delay = 0.0

    def do_GET(self):
        # {"責務":{"do_GET":"健康確認の要求に、上限を含まない応答を返す（確認を飛ばさせる）"}}
        body = json.dumps({"status": "ok"}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        # {"責務":{"do_POST":"chat の要求を受け、delay 秒待ってから答えを返す"},"処理":["本文を読み捨てる","delay 秒待つ","choices の形で答えを返す"]}
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        time.sleep(FakeStrata.delay)
        body = json.dumps({"choices": [{"message": {"content": FakeStrata.reply}}]}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass  # 時間切れで切られた接続への書込みは、試験の対象外として黙って捨てる

    def log_message(self, *args):
        pass


def closed_port_url():
    # {"責務":{"closed_port_url":"今は誰も待っていないループバックの接続先を作る（接続は必ず拒否される）"},"戻り値":{"url":"http の接続先"}}
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return f"http://127.0.0.1:{port}"


class StrataTimingTest(unittest.TestCase):
    # {"責務":{"StrataTimingTest":"偽の Strata に対して、秒数の測定と未測定の返し方を確かめる"},
    #  "処理":["成功時の秒数（型・遅延との整合・丸め）","未測定（接続失敗・時間切れ）","答えの不一致と秒数の併存"],"引数":[],"戻り値":[],"副作用":{"ネットワーク":"ループバックのみ"}}

    def setUp(self):
        # {"責務":{"setUp":"偽のサーバーを一時ポートで立て、答えと遅延を初期化する"}}
        FakeStrata.reply = "good"
        FakeStrata.delay = 0.0
        self.srv = HTTPServer(("127.0.0.1", 0), FakeStrata)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}"
        self.req = {"text": "great", "labels": ["good", "bad"], "base_url": self.url, "timeout": 5}

    def tearDown(self):
        # {"責務":{"tearDown":"偽のサーバーを止める"}}
        self.srv.shutdown()
        self.srv.server_close()

    def test_success_returns_float_seconds_matching_the_delay(self):
        # 成功時は seconds が float で、遅延（0.3 秒）以上・妥当な上限以内。小数第 3 位で丸める
        FakeStrata.delay = 0.3
        res = strata_judge.strata_judge(self.req)
        self.assertEqual(res["label"], "good")
        self.assertIsInstance(res["seconds"], float)
        self.assertGreaterEqual(res["seconds"], 0.25)
        self.assertLess(res["seconds"], 5.0)
        self.assertEqual(res["seconds"], round(res["seconds"], 3))

    def test_timed_success_is_measured_with_no_error(self):
        # strata_judge_timed は成功時に measured を true にし、error を None にする
        FakeStrata.delay = 0.1
        res = strata_judge.strata_judge_timed(self.req)
        self.assertEqual(res["label"], "good")
        self.assertTrue(res["measured"])
        self.assertIsNone(res["error"])
        self.assertIsInstance(res["seconds"], float)

    def test_unreachable_is_unmeasured_not_success(self):
        # 接続できない時は未測定（seconds と label が None、measured が false）。成功扱いにしない
        req = dict(self.req, base_url=closed_port_url(), timeout=2)
        res = strata_judge.strata_judge_timed(req)
        self.assertEqual(res["seconds"], None)
        self.assertEqual(res["label"], None)
        self.assertFalse(res["measured"])
        self.assertIsInstance(res["error"], str)

    def test_strict_judge_still_raises_for_unreachable(self):
        # strata_judge（従来の契約）は接続できない時に例外のまま。strata_evaluate はこれに依存する
        req = dict(self.req, base_url=closed_port_url(), timeout=2)
        with self.assertRaises(strata_judge.StrataNoReply):
            strata_judge.strata_judge(req)
        with self.assertRaises(ValueError):
            strata_judge.strata_judge(req)

    def test_timeout_is_unmeasured(self):
        # 応答が時間内に返らない時も未測定（秒数は None）。0.1 秒の時間切れに対し、0.6 秒の応答
        FakeStrata.delay = 0.6
        req = dict(self.req, timeout=0.1)
        res = strata_judge.strata_judge_timed(req)
        self.assertFalse(res["measured"])
        self.assertIsNone(res["seconds"])

    def test_wrong_answer_keeps_the_measured_seconds(self):
        # 答えが候補に一致しない時は、Strata は応答したので秒数は残す。label は None（成功扱いにしない）
        FakeStrata.reply = "maybe"
        FakeStrata.delay = 0.05
        res = strata_judge.strata_judge_timed(self.req)
        self.assertTrue(res["measured"])
        self.assertIsNone(res["label"])
        self.assertIsInstance(res["seconds"], float)
        self.assertIn("一致しませんでした", res["error"])

    def test_bad_input_is_refused_before_any_request(self):
        # 入力の誤りは従来どおり ValueError で、送る前に止まる（未測定にはしない）
        with self.assertRaises(ValueError):
            strata_judge.strata_judge_timed({"text": "great", "labels": ["good"], "base_url": self.url})
        with self.assertRaises(ValueError):
            strata_judge.strata_judge_timed(dict(self.req, timeout=0))

    def test_evaluate_still_works_with_seconds_result(self):
        # 評価（strata_evaluate）は seconds を追加しても従来どおり正解率を返す
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "d.tsv"
            data.write_text("good\tgreat\nbad\tawful\n", encoding="utf-8")
            res = strata_judge.strata_evaluate({"dataset": str(data), "base_url": self.url, "timeout": 5})
        self.assertEqual(res["accuracy"], 0.5)
        self.assertEqual(res["rows"], 2)


if __name__ == "__main__":
    unittest.main()
