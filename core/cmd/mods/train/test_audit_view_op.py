# 監査閲覧の op（audit_view_op）の試験（U1404）。一時フォルダだけを使い、ネットワークは使わない。
# {"責務":{"test_audit_view_op":"audit_view の op が既定の鍵を正しく扱い、場所が無い時は空の結果と理由を返し、画面の許可リストに入っていることを確かめる"},
#  "処理":["要求の鍵が無い時の既定（絞らない・既定の件数）","監査記録の場所が無い時は空の結果と理由の文","場所があれば記録を返す（絞り込みは view_audit に任せる）","LEARN_OPS と OPS に audit_view がある"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダを使う。環境変数を一時的に変える"}
import json
import os
import tempfile
import unittest
from unittest import mock

import audit_log
import serve_main
import trainer

# 試験用の記録（時刻・利用者・操作・結果だけ）
ROWS = [
    {"time": "2026-01-01T00:00:00Z", "user": "alice", "op": "/ops/train", "result": "開始"},
    {"time": "2026-01-02T00:00:00Z", "user": "bob", "op": "/package", "result": "成功"},
]


class AuditViewOpTest(unittest.TestCase):
    # {"責務":{"AuditViewOpTest":"audit_view_op の単体の試験"},"引数":{},"戻り値":{},"副作用":{"環境変数":"試験の間だけ変える"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "audit.jsonl")
        with open(self.path, "w", encoding="utf-8") as f:
            for row in ROWS:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

    # {"責務":{"_env":"監査記録の場所の環境変数だけを設定した辞書を、試験の間だけ os.environ に入れる"},"引数":{"path":"記録のパス（None なら環境変数を消す）"},"戻り値":"patch の文脈"}
    def _env(self, path):
        env = {k: v for k, v in os.environ.items() if k != audit_log.TRAIN_AUDIT_ENV}
        if path is not None:
            env[audit_log.TRAIN_AUDIT_ENV] = path
        return mock.patch.dict(os.environ, env, clear=True)

    def test_default_keys_return_all_records(self):
        # 鍵が無ければ絞らず、既定の件数の中で全件を返す
        with self._env(self.path):
            res = trainer.audit_view_op({})
        self.assertEqual(res["records"], ROWS)
        self.assertIsNone(res["reason"])

    def test_none_values_match_missing_keys(self):
        # None の値は鍵が無い時と同じ扱い
        with self._env(self.path):
            res = trainer.audit_view_op({"since": None, "until": None, "user": None, "op": None, "limit": None})
        self.assertEqual(res["records"], ROWS)

    def test_filters_pass_through(self):
        # 利用者と操作の絞り込みは view_audit に渡る
        with self._env(self.path):
            res = trainer.audit_view_op({"user": "bob"})
        self.assertEqual([r["user"] for r in res["records"]], ["bob"])

    def test_missing_audit_location_returns_empty_with_reason(self):
        # 監査記録の場所が無い時は空の結果と理由の文を返し、例外にしない
        with self._env(None):
            res = trainer.audit_view_op({"user": "alice"})
        self.assertEqual(res["records"], [])
        self.assertIsInstance(res["reason"], str)
        self.assertTrue(res["reason"])

    def test_result_does_not_expose_path(self):
        # 応答に記録ファイルの場所（絶対パス）を含めない
        with self._env(self.path):
            res = trainer.audit_view_op({})
        self.assertNotIn(self.tmp.name, json.dumps(res, ensure_ascii=False))

    def test_invalid_range_is_input_error(self):
        # since が until より後は入力の誤りとして InputError
        with self._env(self.path):
            with self.assertRaises(trainer.InputError):
                trainer.audit_view_op({"since": "2026-01-05T00:00:00Z", "until": "2026-01-01T00:00:00Z"})

    def test_non_dict_request_is_input_error(self):
        with self.assertRaises(trainer.InputError):
            trainer.audit_view_op(["x"])

    def test_op_is_registered_for_screen(self):
        # 画面の許可リストと、trainer の op 表の両方に audit_view がある
        self.assertIn("audit_view", serve_main.LEARN_OPS)
        self.assertIs(trainer.OPS["audit_view"], trainer.audit_view_op)


if __name__ == "__main__":
    unittest.main()
