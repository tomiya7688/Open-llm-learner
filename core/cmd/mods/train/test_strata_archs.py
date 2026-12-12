#!/usr/bin/env python3
# Strata 連携を、他の arch（gru・ssm・transformer）の成果物の判定ラベルで確かめる試験（U720）と、スタブでの応答時間の計測。
# 実 Strata には届かないため、ループバックの偽サーバー（スタブ）だけを使う。実 Strata の速度は未確認。
# {"責務":{"module":"arch ごとの判定ラベルでの要求の形・答えの照合・応答時間の計測を、スタブで確かめる"},
#  "処理":["スタブが受けた要求（経路・messages・max_tokens）を記録し形を確かめる","gru・ssm・transformer 由来のラベル集合で判断し、一致と不一致を確かめる","スタブでの応答時間を複数回測り、遅延以上で上限以内であることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ネットワーク":"ループバックの一時ポートだけ"}}
import json
import statistics
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import strata_judge  # noqa: E402

# 既存の成果物の形（arch ごとの判定ラベル集合）。Strata 側は arch を知らないので、ラベルの違いだけが入力に現れる
ARCH_LABELS = {
    "gru": ["positive", "negative"],
    "ssm": ["spam", "ham", "unknown"],
    "transformer": ["good", "bad", "neutral"],
}


class StubStrata(BaseHTTPRequestHandler):
    # {"責務":{"StubStrata":"健康確認と chat を真似、受けた chat の本文を記録するスタブ"},"フィールド":{"reply":"返す答え","delay":"遅延秒","seen":"受けた chat 本文の一覧","paths":"受けた POST の経路"}}
    reply = ""
    delay = 0.0
    seen = []
    paths = []

    def _send(self, obj):
        # {"責務":{"_send":"JSON を 200 で返す"},"引数":{"obj":"返す辞書"}}
        body = json.dumps(obj).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        # {"責務":{"do_GET":"健康確認に ok を返す"}}
        self._send({"status": "ok"})

    def do_POST(self):
        # {"責務":{"do_POST":"本文を記録し、遅延後に choices の形で答える"}}
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            StubStrata.seen.append(json.loads(raw))
        except ValueError:
            StubStrata.seen.append(None)
        StubStrata.paths.append(self.path)
        time.sleep(StubStrata.delay)
        self._send({"choices": [{"message": {"content": StubStrata.reply}}]})

    def log_message(self, *args):
        pass


class StrataArchsTest(unittest.TestCase):
    # {"責務":{"StrataArchsTest":"arch ごとのラベル集合での要求・応答の形と、スタブでの応答時間"},"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"スタブを立てて記録を空にする"}}
        StubStrata.reply, StubStrata.delay, StubStrata.seen, StubStrata.paths = "", 0.0, [], []
        self.srv = HTTPServer(("127.0.0.1", 0), StubStrata)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}"

    def tearDown(self):
        # {"責務":{"tearDown":"スタブを止める"}}
        self.srv.shutdown()
        self.srv.server_close()

    # {"責務":{"test_request_and_response_shape_per_arch":"各 arch のラベルで、要求に全ラベルが入り max_tokens が 16 で、答えが正しいラベルになる"},"引数":[],"戻り値":[]}
    def test_request_and_response_shape_per_arch(self):
        for arch, labels in ARCH_LABELS.items():
            with self.subTest(arch=arch):
                StubStrata.seen.clear()
                StubStrata.reply = labels[-1]
                res = strata_judge.strata_judge({"text": f"{arch} sample", "labels": labels, "base_url": self.url, "timeout": 5})
                self.assertEqual(res["label"], labels[-1])
                chat = [b for b in StubStrata.seen if b and "messages" in b]
                self.assertEqual(len(chat), 1)
                self.assertEqual(chat[0]["max_tokens"], 16)
                joined = json.dumps(chat[0]["messages"], ensure_ascii=False)
                for lab in labels:
                    self.assertIn(lab, joined)
                self.assertIn(f"{arch} sample", joined)

    # {"責務":{"test_unmatched_reply_per_arch":"候補に無い答えは、どの arch のラベルでも label None の不一致として返る"},"引数":[],"戻り値":[]}
    def test_unmatched_reply_per_arch(self):
        StubStrata.reply = "something-else"
        for arch, labels in ARCH_LABELS.items():
            with self.subTest(arch=arch):
                res = strata_judge.strata_judge_timed({"text": "t", "labels": labels, "base_url": self.url, "timeout": 5})
                self.assertIsNone(res["label"])
                self.assertTrue(res["measured"])
                with self.assertRaises(ValueError):
                    strata_judge.strata_judge({"text": "t", "labels": labels, "base_url": self.url, "timeout": 5})

    # {"責務":{"test_stub_latency_measurement":"スタブでの応答時間を 5 回測り、遅延以上・上限以内で、丸めが小数第 3 位であることを確かめる（実 Strata の速度ではない）"},"引数":[],"戻り値":[]}
    def test_stub_latency_measurement(self):
        StubStrata.delay = 0.05
        StubStrata.reply = "ham"
        secs = []
        for _ in range(5):
            res = strata_judge.strata_judge_timed({"text": "t", "labels": ARCH_LABELS["ssm"], "base_url": self.url, "timeout": 5})
            self.assertTrue(res["measured"])
            secs.append(res["seconds"])
        self.assertGreaterEqual(min(secs), 0.045)
        self.assertLess(max(secs), 2.0)
        self.assertLess(statistics.median(secs), 1.0)
        for s in secs:
            self.assertEqual(s, round(s, 3))


if __name__ == "__main__":
    unittest.main()
