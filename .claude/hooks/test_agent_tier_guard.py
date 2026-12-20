"""agent_tier_guard の判定（haiku 常時許可・非 haiku の上限 5%）を確かめる試験です。"""

import importlib.util
import io
import os
import unittest
from contextlib import redirect_stderr

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("agent_tier_guard", os.path.join(_HERE, "agent_tier_guard.py"))
guard = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(guard)


class AgentTierGuardTest(unittest.TestCase):
    # {"責務": "haiku の許可、非 haiku の上限での拒否、Agent 以外の無視を確かめる", "処理": "decide に模擬の入力と台帳を渡し、終了コードと台帳を検査する", "引数": {}, "戻り値": "なし", "副作用": "なし（台帳は引数の辞書で扱う）", "エラー": "失敗時は unittest の失敗", "補足": "実績の台帳を初期値にした時の判定を含む"}

    def _call(self, model, ledger):
        # 模擬の Agent 呼び出しを判定し、終了コード・台帳・stderr を返す
        payload = {"tool_name": "Agent", "tool_input": ({"model": model} if model else {})}
        err = io.StringIO()
        with redirect_stderr(err):
            code, counts = guard.decide(payload, ledger)
        return code, counts, err.getvalue()

    def test_haiku_always_allowed_and_counted(self):
        # haiku は上限に関係なく許可され、haiku として数えられることを確かめる
        code, counts, _ = self._call("haiku", {"haiku": 10, "sonnet": 5, "other": 5})
        self.assertEqual(code, 0)
        self.assertEqual(counts["haiku"], 11)

    def test_sonnet_denied_when_over_limit(self):
        # 実績の台帳（非 haiku が約 15%）では sonnet は拒否されることを確かめる
        code, counts, err = self._call("sonnet", {"haiku": 1027, "sonnet": 125, "other": 56})
        self.assertEqual(code, guard.DENY)
        self.assertEqual(counts["sonnet"], 125)
        self.assertIn("haiku を指定", err)

    def test_unspecified_and_opus_denied_when_over_limit(self):
        # モデル未指定と opus も、上限を超える時は拒否されることを確かめる
        ledger = {"haiku": 1027, "sonnet": 125, "other": 56}
        self.assertEqual(self._call(None, ledger)[0], guard.DENY)
        self.assertEqual(self._call("opus", ledger)[0], guard.DENY)

    def test_sonnet_allowed_when_under_limit(self):
        # 非 haiku が上限の内側なら sonnet は許可され、数えられることを確かめる
        code, counts, _ = self._call("sonnet", {"haiku": 4000, "sonnet": 100, "other": 0})
        self.assertEqual(code, 0)
        self.assertEqual(counts["sonnet"], 101)

    def test_non_agent_tool_is_ignored(self):
        # Agent 以外の呼び出しは判定せず、台帳を変えないことを確かめる
        ledger = {"haiku": 1, "sonnet": 0, "other": 0}
        code, counts = guard.decide({"tool_name": "Bash", "tool_input": {}}, ledger)
        self.assertEqual(code, 0)
        self.assertEqual(counts, ledger)


if __name__ == "__main__":
    unittest.main()
