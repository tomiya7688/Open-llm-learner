#!/usr/bin/env python3
# 利用者ごとの学習の回数と成果物の容量の上限（U945）の試験。
# {"責務":{"module":"上限の判定・設定の読込み・配信越しの拒否（429・監査の 拒否 の行・成果物を消さない）を確かめる"},
#  "処理":["判定の関数を直接呼ぶ試験と、配信を起動して /ops/train を送る試験に分ける","配信の試験は学習を始めない（拒否の経路だけ）"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダだけ","通信":"127.0.0.1 の一時ポート"}}
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

import audit_log
import ngram
import serve_main
import user_quota

ALICE = "alice-token-0123456789"  # 回数の上限が 0 の利用者のトークン（16 文字以上）
BOB = "bob-token-0123456789ab"  # 容量の上限が 10 バイトの利用者のトークン


# {"責務":{"QuotaRuleTest":"上限の判定（回数・容量・admin・上限の無い利用者）と設定の読込み、受理回数の数え方を確かめる"},"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}
class QuotaRuleTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダと、判定に使う上限の表を用意する"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.quotas = {
            "alice": {"daily_runs": 2, "max_bytes": 10, "artifact_dir": None},
            "bob": {"daily_runs": None, "max_bytes": None, "artifact_dir": None},
        }

    # {"責務":{"test_no_limit_user_is_always_allowed":"上限の無い利用者は、回数や容量が多くても許可される（今と同じ）"},"引数":{},"戻り値":"なし","エラー":"失敗は AssertionError"}
    def test_no_limit_user_is_always_allowed(self):
        self.assertEqual(user_quota.check_quota("carol", "user", 999, 10**12, self.quotas), (True, None))
        self.assertEqual(user_quota.check_quota("bob", "user", 999, 10**12, self.quotas), (True, None))

    # {"責務":{"test_daily_runs_over_limit_is_denied_with_reason":"回数の上限を超えると拒否し、日本語の理由（上限・管理者への連絡）を返す"},"引数":{},"戻り値":"なし","エラー":"失敗は AssertionError"}
    def test_daily_runs_over_limit_is_denied_with_reason(self):
        self.assertEqual(user_quota.check_quota("alice", "user", 2, 0, self.quotas), (True, None))
        allowed, reason = user_quota.check_quota("alice", "user", 3, 0, self.quotas)
        self.assertFalse(allowed)
        self.assertIn("開始回数の上限（2 回）", reason)
        self.assertIn("管理者に連絡してください", reason)

    # {"責務":{"test_bytes_over_limit_is_denied":"成果物の合計が上限を超えると拒否し、ちょうどの時は許可する"},"引数":{},"戻り値":"なし","エラー":"失敗は AssertionError"}
    def test_bytes_over_limit_is_denied(self):
        self.assertEqual(user_quota.check_quota("alice", "user", 1, 10, self.quotas), (True, None))
        allowed, reason = user_quota.check_quota("alice", "user", 1, 11, self.quotas)
        self.assertFalse(allowed)
        self.assertIn("バイト", reason)

    # {"責務":{"test_admin_is_never_denied":"admin は上限を超えていても拒否されない"},"引数":{},"戻り値":"なし","エラー":"失敗は AssertionError"}
    def test_admin_is_never_denied(self):
        self.assertEqual(user_quota.check_quota("alice", "admin", 99, 10**9, self.quotas), (True, None))

    # {"責務":{"test_load_quota_reads_and_rejects_bad_values":"設定の読込みは省略を上限なしとして揃え、値の形が不正なら ValueError にする"},"引数":{},"戻り値":"なし","エラー":"失敗は AssertionError"}
    def test_load_quota_reads_and_rejects_bad_values(self):
        path = os.path.join(self.tmp.name, "quota.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "users": {"alice": {"daily_runs": 3}}}, f)
        self.assertEqual(user_quota.load_quota(path)["alice"],
                         {"daily_runs": 3, "max_bytes": None, "artifact_dir": None})
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "users": {"alice": {"daily_runs": "3"}}}, f)
        with self.assertRaises(ValueError):
            user_quota.load_quota(path)

    # {"責務":{"test_accepted_starts_exclude_rejected_requests":"今日の受理回数は 開始 から拒否の行を引いた数で、他の利用者の分は数えない"},"引数":{},"戻り値":"なし","エラー":"失敗は AssertionError"}
    def test_accepted_starts_exclude_rejected_requests(self):
        path = os.path.join(self.tmp.name, "audit.jsonl")
        log = audit_log.AuditLog(path)
        for _ in range(3):
            log.append("alice", "/ops/train", "開始")
        log.append("alice", "/quota/train", "失敗")
        self.assertEqual(user_quota.accepted_starts_today(path, "alice"), 2)
        self.assertEqual(user_quota.accepted_starts_today(path, "bob"), 0)

    # {"責務":{"test_artifact_bytes_counts_folder":"成果物フォルダの合計を数え、無ければ 0 にする"},"引数":{},"戻り値":"なし","エラー":"失敗は AssertionError"}
    def test_artifact_bytes_counts_folder(self):
        folder = os.path.join(self.tmp.name, "out")
        os.mkdir(folder)
        for name, size in (("a.bin", 20), ("b.bin", 10)):
            with open(os.path.join(folder, name), "wb") as f:
                f.write(b"x" * size)
        self.assertEqual(user_quota.artifact_bytes({"artifact_dir": folder}), 30)
        self.assertEqual(user_quota.artifact_bytes({"artifact_dir": os.path.join(self.tmp.name, "none")}), 0)


# {"責務":{"QuotaServeTest":"配信越しの /ops/train が上限で拒否される時の 429・監査の行・既存の成果物の保存を確かめる"},"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ","通信":"127.0.0.1 の一時ポート"}}
class QuotaServeTest(unittest.TestCase):
    # {"責務":{"setUp":"モデル・上限の設定・成果物フォルダを作り、認証と監査と上限つきの配信を起こす"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"一時フォルダを作る","通信":"一時ポートを開く"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        data = os.path.join(self.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abababab" * 20)
        self.model = os.path.join(self.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": self.model, "order": 3})
        self.bob_dir = os.path.join(self.tmp.name, "bob_out")
        os.mkdir(self.bob_dir)
        self.bob_file = os.path.join(self.bob_dir, "out.bin")
        with open(self.bob_file, "wb") as f:
            f.write(b"y" * 100)  # 上限の 10 バイトを超えている既存の成果物
        self.quota_path = os.path.join(self.tmp.name, "quota.json")
        with open(self.quota_path, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "users": {
                "alice": {"daily_runs": 0},
                "bob": {"max_bytes": 10, "artifact_dir": self.bob_dir},
            }}, f)
        self.audit_path = os.path.join(self.tmp.name, "audit.jsonl")
        srv = serve_main.build_server("ngram", self.model, token={"alice": ALICE, "bob": BOB},
                                      audit=audit_log.AuditLog(self.audit_path), quota_path=self.quota_path)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(t.join, 5)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        self.base = f"http://127.0.0.1:{srv.server_address[1]}"

    # {"責務":{"_post_train":"認証つきで /ops/train を送り、(状態, 応答の JSON) を返す（学習は始まらない経路だけを使う）"},"引数":{"auth":"Authorization の値"},"戻り値":{"result":"(状態, 辞書)"},"エラー":"なし"}
    def _post_train(self, auth):
        req = urllib.request.Request(self.base + "/ops/train", data=b"{}", method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + auth})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")

    # {"責務":{"test_daily_limit_rejects_with_429_and_audit_line":"回数の上限で 429 と日本語の理由を返し、拒否の行を 1 行足し、token を書かない"},"引数":{},"戻り値":"なし","エラー":"失敗は AssertionError"}
    def test_daily_limit_rejects_with_429_and_audit_line(self):
        status, body = self._post_train(ALICE)
        self.assertEqual(status, 429)
        self.assertIn("上限", body["error"])
        with open(self.audit_path, encoding="utf-8") as f:
            text = f.read()
        rows = [json.loads(x) for x in text.splitlines()]
        self.assertEqual([(r["user"], r["op"], r["result"]) for r in rows],
                         [("alice", "/ops/train", "開始"), ("alice", "/quota/train", "失敗"), ("alice", "/ops/train", "失敗")])
        self.assertNotIn(ALICE, text)
        self.assertNotIn(BOB, text)

    # {"責務":{"test_bytes_limit_rejects_and_keeps_existing_artifacts":"容量の上限で拒否し、既存の成果物を消さない"},"引数":{},"戻り値":"なし","エラー":"失敗は AssertionError"}
    def test_bytes_limit_rejects_and_keeps_existing_artifacts(self):
        status, body = self._post_train(BOB)
        self.assertEqual(status, 429)
        self.assertIn("バイト", body["error"])
        self.assertTrue(os.path.isfile(self.bob_file))
        self.assertEqual(os.path.getsize(self.bob_file), 100)


if __name__ == "__main__":
    unittest.main()
