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
import unittest.mock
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


# {"責務":{"ToolInterruptTest":"道具の実行の中断（W41）の試験。中断の旗が次の段の前と道具の前で効き、結果に「中断」が出ることを確かめる"},"処理":["旗を立てた時の run_flow の振る舞いを確かめる","中断の op の受理・拒否を確かめる","agent_run が run_id の旗を run_flow へ渡し、終わったら登録を外すことを確かめる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに N-gram の成果物を書く"}}
class ToolInterruptTest(unittest.TestCase):

    def setUp(self):
        # {"責務":{"setUp":"試験ごとに、登録簿を空にして始める"},"処理":["RUN_INTERRUPTS を空にする"],"引数":[],"戻り値":[],"副作用":{"登録簿":"空にする"}}
        agent.RUN_INTERRUPTS.clear()

    def test_flag_set_before_first_step_stops_without_generating(self):
        # {"責務":{"test_flag_set_before_first_step_stops_without_generating":"旗が最初から立っていれば、生成も道具も使わず中断になることを確かめる"},"処理":["旗を立てた状態で run_flow を呼ぶ","生成が呼ばれず、status が interrupted で、中断の段が一つ残ることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        calls = []
        res = agent.run_flow("目標", lambda p: calls.append(1) or "FINAL: x", max_steps=3, interrupted=lambda: True)
        self.assertEqual(res["status"], "interrupted")
        self.assertIsNone(res["answer"])
        self.assertEqual(calls, [])
        self.assertEqual(res["steps"], [{"kind": "interrupted", "action": None, "observation": "中断"}])

    def test_flag_set_during_tool_stops_at_next_step(self):
        # {"責務":{"test_flag_set_during_tool_stops_at_next_step":"道具の実行の中に旗が立つと、次の段の前で止まることを確かめる"},"処理":["道具が旗を立てる","二段目の前で止まり、道具は一回しか呼ばれないことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        flag = {"on": False}
        tool_calls = []

        def tool(args):
            tool_calls.append(args)
            flag["on"] = True  # 道具の実行の途中で中断が届いた、という場面
            return "ok"

        gen = scripted(['ACTION: {"tool": "t", "args": {}}'] * 3)
        res = agent.run_flow("目標", gen, max_steps=3, tools={"t": tool}, interrupted=lambda: flag["on"])
        self.assertEqual(res["status"], "interrupted")
        self.assertEqual(len(tool_calls), 1)
        self.assertEqual([s["kind"] for s in res["steps"]], ["action", "interrupted"])
        self.assertEqual(res["steps"][-1]["observation"], "中断")

    def test_flag_set_during_generation_skips_the_tool(self):
        # {"責務":{"test_flag_set_during_generation_skips_the_tool":"生成の間に旗が立つと、その段の道具は実行されないことを確かめる"},"処理":["生成が旗を立てて ACTION を返す","道具が呼ばれず、中断になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        flag = {"on": False}
        tool_calls = []

        def gen(prompt):
            flag["on"] = True  # 生成の間に中断が届いた、という場面
            return 'ACTION: {"tool": "t", "args": {}}'

        res = agent.run_flow("目標", gen, max_steps=2, tools={"t": lambda a: tool_calls.append(a) or "x"},
                             interrupted=lambda: flag["on"])
        self.assertEqual(res["status"], "interrupted")
        self.assertEqual(tool_calls, [])
        self.assertEqual(res["steps"], [{"kind": "interrupted", "action": None, "observation": "中断"}])

    def test_without_interrupt_function_the_flow_is_unchanged(self):
        # {"責務":{"test_without_interrupt_function_the_flow_is_unchanged":"中断の関数を渡さない時は、従来どおり final で終わることを確かめる"},"処理":["中断なしで FINAL を返す生成を使う","final で終わることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = agent.run_flow("目標", scripted(["FINAL: 答え"]), max_steps=1)
        self.assertEqual(res["status"], "final")
        self.assertEqual(res["answer"], "答え")

    def test_interrupt_op_accepts_only_running_runs(self):
        # {"責務":{"test_interrupt_op_accepts_only_running_runs":"動いている run_id は受理し、動いていない run_id は拒否することを確かめる"},"処理":["登録が無い時は accepted が false","登録すると true になり旗が立つ","外すと再び false"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(agent.agent_interrupt_op({"run_id": "run-a"}), {"accepted": False})
        flag = agent.register_run("run-a")
        self.assertFalse(flag.is_set())
        self.assertEqual(agent.agent_interrupt_op({"run_id": "run-a"}), {"accepted": True})
        self.assertTrue(flag.is_set())
        agent.unregister_run("run-a")
        self.assertEqual(agent.agent_interrupt_op({"run_id": "run-a"}), {"accepted": False})

    def test_interrupt_op_and_register_reject_bad_run_id(self):
        # {"責務":{"test_interrupt_op_and_register_reject_bad_run_id":"run_id の型・空・字数の上限の不正を拒否することを確かめる"},"処理":["空・型違い・上限超えを ValueError にする","同じ名前の二重登録を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        for bad in ({}, {"run_id": ""}, {"run_id": 3}, {"run_id": "x" * (agent.RUN_ID_LIMIT + 1)}):
            with self.assertRaises(ValueError):
                agent.agent_interrupt_op(bad)
        agent.register_run("dup")
        with self.assertRaises(ValueError):
            agent.register_run("dup")

    def test_agent_run_passes_flag_and_unregisters_after_run(self):
        # {"責務":{"test_agent_run_passes_flag_and_unregisters_after_run":"agent_run が run_id の旗を run_flow へ渡し、終わったら登録を外すことを確かめる"},"処理":["run_flow を観測する関数に差し替える","観測の中で中断 op を呼び、旗が run_flow から見えることを確かめる","終わった後に登録簿から外れていることを確かめる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに N-gram の成果物を書く"}}
        seen = {}
        real_run_flow = agent.run_flow

        def spy(goal, generate, max_steps=None, tools=None, max_seconds=None, interrupted=None):
            seen["before"] = interrupted()
            seen["accepted"] = agent.agent_interrupt_op({"run_id": "wire-1"})["accepted"]
            seen["after"] = interrupted()
            return real_run_flow(goal, scripted(["FINAL: ok"]), max_steps, tools=tools, interrupted=interrupted)

        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.txt")
            with open(data, "wb") as f:
                f.write(b"ACTION: abc FINAL: abc " * 40)
            model = os.path.join(tmp, "model")
            ngram.ngram_train({"dataset": data, "out_dir": model, "order": 4})
            with unittest.mock.patch.object(agent, "run_flow", side_effect=spy):
                res = agent.agent_run({"goal": "abc", "model_dir": model, "max_steps": 1,
                                       "max_new_tokens": 8, "seed": 0, "run_id": "wire-1"})
        self.assertEqual(seen, {"before": False, "accepted": True, "after": True})
        self.assertEqual(res["status"], "interrupted")  # 旗が立ったので、run_flow は次の段の前で止まる
        self.assertNotIn("wire-1", agent.RUN_INTERRUPTS)

    def test_agent_run_rejects_bad_run_id_before_running(self):
        # {"責務":{"test_agent_run_rejects_bad_run_id_before_running":"agent_run が不正な run_id を実行の前に拒否し、登録を残さないことを確かめる"},"処理":["型の違う run_id で agent_run を呼ぶ","ValueError と、登録簿が空のままであることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            agent.agent_run({"goal": "x", "model_dir": "m", "run_id": 7})
        self.assertEqual(agent.RUN_INTERRUPTS, {})


if __name__ == "__main__":
    unittest.main()
