#!/usr/bin/env python3
# 道具の内部の失敗（ValueError 以外）が、観察のエラーとして返り、実行全体を止めないことを確かめる試験（U246）。
# {"責務":{"AgentToolFailureTest":"ファイルの読込みなどで道具が例外を投げても、観察になり、次のステップに進むことを確かめる"},
#  "処理":["OSError と ZeroDivisionError を投げる道具を作る","call_tool が ERROR の観察を返すことを見る","run_flow が最後まで進み、観察が transcript に入ることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent  # noqa: E402


def _broken_os(_args):
    # {"責務":{"_broken_os":"読込みに失敗したことを模す"},"引数":{"_args":"未使用"},"戻り値":"なし（例外）"}
    raise OSError("読めません")


def _broken_div(_args):
    # {"責務":{"_broken_div":"計算の失敗を模す"},"引数":{"_args":"未使用"},"戻り値":"なし（例外）"}
    return 1 / 0


class AgentToolFailureTest(unittest.TestCase):
    # {"責務":{"AgentToolFailureTest":"道具の内部の失敗が観察になることを確かめる"},"処理":["道具を一つ作る","call_tool と run_flow で結果を見る"],"引数":[],"戻り値":[]}

    def test_internal_tool_errors_become_observations(self):
        # OSError・ZeroDivisionError は ok が false の観察になり、例外は外に出ない
        tools = {"read": _broken_os, "calc": _broken_div}
        for name in ("read", "calc"):
            with self.subTest(tool=name):
                res = agent.call_tool('{"tool": "%s", "args": {}}' % name, tools)
                self.assertFalse(res["ok"])
                self.assertTrue(res["observation"].startswith("ERROR:"))

    def test_run_continues_after_a_tool_crash(self):
        # 道具が落ちても、次のモデルの行動まで進み、最後の答えで終わる
        replies = iter([
            'ACTION: {"tool": "read", "args": {}}',
            "FINAL: 完了",
        ])
        result = agent.run_flow("試す", lambda _p: next(replies), max_steps=4, tools={"read": _broken_os})
        self.assertEqual(result["status"], "final")
        self.assertEqual(result["answer"], "完了")
        self.assertTrue(any("ERROR:" in str(step) for step in result["steps"]))


if __name__ == "__main__":
    unittest.main()
