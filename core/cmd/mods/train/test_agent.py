#!/usr/bin/env python3
# エージェントの実行器の試験: 道具の呼出し・観察の追記・FINAL での終了・上限・不正な行動の扱い、N-gram を Model にした end-to-end。
# {"責務":{"AgentTest":"Model + Tools + Flow の手順が、行動の書式と上限に従って動くことを確かめる"},
#  "処理":["固定応答の Model で道具の呼出しと観察を確かめる","FINAL で終わることと上限で終わることを確かめる","未知の道具・不正な引数を観察のエラーにすることを確かめる","N-gram の成果物を Model にした agent_run の構造を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに N-gram の成果物を書く"}}
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent  # noqa: E402
import ngram  # noqa: E402


def scripted(outputs):
    # {"責務":{"scripted":"決められた出力を順に返す Model を作る"},"引数":{"outputs":"出力の一覧"},"戻り値":"generate 関数","副作用":{}}
    it = iter(outputs)
    return lambda prompt: next(it)


class AgentTest(unittest.TestCase):
    # {"責務":{"AgentTest":"エージェントの実行器の試験"},"処理":["道具・観察・終了の振る舞いを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_tool_call_then_final(self):
        # {"責務":{"test_tool_call_then_final":"道具を呼び、観察を見て FINAL で終わることを確かめる"},"処理":["要求の道具を呼ぶ","FINAL で終わる"],"引数":[],"戻り値":[],"副作用":{}}
        gen = scripted([
            'ACTION: {"tool": "txt2img_request", "args": {"prompt": "a red bridge"}}',
            "FINAL: 赤い橋の要求を作りました",
        ])
        res = agent.run_flow("赤い橋の画像を頼む", gen, max_steps=4)
        self.assertEqual(res["status"], "final")
        self.assertEqual(res["answer"], "赤い橋の要求を作りました")
        self.assertEqual(res["steps"][0]["kind"], "action")
        obs = json.loads(res["steps"][0]["observation"])
        self.assertEqual(obs["runtime"], "image-gen")

    def test_observation_is_appended_to_transcript(self):
        # {"責務":{"test_observation_is_appended_to_transcript":"次の入力に観察が入ることを確かめる"},"処理":["二番目の入力を記録する","観察の行があることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        seen = []

        def gen(prompt):
            seen.append(prompt)
            if len(seen) == 1:
                return 'ACTION: {"tool": "judgment_check", "args": {"input": "text", "output": "label", "runtime": "linear-text"}}'
            return "FINAL: ok"

        agent.run_flow("確かめる", gen, max_steps=3)
        self.assertIn("OBSERVATION: ok", seen[1])
        self.assertIn("GOAL: 確かめる", seen[1])

    def test_max_steps_stops_the_loop(self):
        # {"責務":{"test_max_steps_stops_the_loop":"FINAL が無いと上限で止まることを確かめる"},"処理":["毎回道具を呼ぶ Model を使う","max_steps で止まることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        calls = []

        def gen(prompt):
            calls.append(1)
            return 'ACTION: {"tool": "judgment_check", "args": {"input": "text", "output": "image", "runtime": "native"}}'

        res = agent.run_flow("永遠に続ける", gen, max_steps=2)
        self.assertEqual(res["status"], "max_steps")
        self.assertIsNone(res["answer"])
        self.assertEqual(len(calls), 2)

    def test_unknown_tool_and_bad_args_become_observations(self):
        # {"責務":{"test_unknown_tool_and_bad_args_become_observations":"未知の道具や不正な引数を、例外でなく観察のエラーにすることを確かめる"},"処理":["未知の道具","引数が不正な要求","行動の JSON が壊れている場合"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertTrue(agent.call_tool('{"tool": "rm_everything", "args": {}}')["observation"].startswith("ERROR"))
        self.assertFalse(agent.call_tool('{"tool": "txt2img_request", "args": {"prompt": ""}}')["ok"])
        self.assertFalse(agent.call_tool("not json")["ok"])
        self.assertFalse(agent.call_tool('{"tool": "txt2img_request", "args": []}')["ok"])

    def test_no_action_line_is_noted_and_retried(self):
        # {"責務":{"test_no_action_line_is_noted_and_retried":"行動の無い出力は注意を追記して次へ進むことを確かめる"},"処理":["行動の無い出力を返す","次の FINAL で終わることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = agent.run_flow("確かめる", scripted(["ただの文章", "FINAL: 最後"]), max_steps=3)
        self.assertEqual(res["status"], "final")
        self.assertEqual(res["steps"][0]["kind"], "none")

    def test_observation_is_capped(self):
        # {"責務":{"test_observation_is_capped":"道具の出力が上限の字数で切り詰められることを確かめる"},"処理":["長い出力を返す道具を登録する","観察の字数を確かめる"],"引数":[],"戻り値":[],"副作用":{"登録":"試験の間だけ TOOLS に追加し、後で戻す"}}
        agent.TOOLS["long"] = lambda args: "x" * 5000
        try:
            res = agent.call_tool('{"tool": "long", "args": {}}')
        finally:
            del agent.TOOLS["long"]
        self.assertEqual(len(res["observation"]), agent.OBSERVATION_LIMIT)

    def test_invalid_goal_and_steps_are_rejected(self):
        # {"責務":{"test_invalid_goal_and_steps_are_rejected":"目標と上限の不正を拒否することを確かめる"},"処理":["空の目標","上限の範囲外"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            agent.run_flow("  ", scripted([]), max_steps=2)
        with self.assertRaises(ValueError):
            agent.run_flow("x", scripted([]), max_steps=9)

    def test_end_to_end_with_ngram_model(self):
        # {"責務":{"test_end_to_end_with_ngram_model":"N-gram の成果物を Model にして agent_run の構造を確かめる（答えの質は問わない）"},"処理":["N-gram を学習する","agent_run を呼ぶ","status と steps の構造を確かめる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.txt")
            with open(data, "wb") as f:
                f.write(b"ACTION: abc FINAL: abc " * 40)
            model = os.path.join(tmp, "model")
            ngram.ngram_train({"dataset": data, "out_dir": model, "order": 4})
            res = agent.agent_run({"goal": "abc を答える", "model_dir": model,
                                   "max_steps": 2, "max_new_tokens": 16, "seed": 0})
            self.assertIn(res["status"], ("final", "max_steps"))
            self.assertLessEqual(len(res["steps"]), 2)
            for step in res["steps"]:
                self.assertIn(step["kind"], ("final", "action", "none"))

    def test_agent_run_rejects_bad_input(self):
        # {"責務":{"test_agent_run_rejects_bad_input":"agent_run の入力の不正を拒否することを確かめる"},"処理":["model_dir が無い","max_new_tokens が範囲外"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x"})
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": "m", "max_new_tokens": 0})


if __name__ == "__main__":
    unittest.main()
