# エージェントの実行器の境界値と道具の引数の試験。step 数の上限ちょうど、不正な ACTION の形、引数の省略を確かめる。
# {"責務":{"AgentEdgeTest":"Flow と道具の呼出しの境界値（上限ちょうど・不正な形・省略）を確かめる"},
#  "処理":["max_steps の 1 と 8 は通し、0・9・bool は拒否する","ACTION が辞書でない・tool が無い時は観察に誤りを返す","args を省くと空の辞書で道具を呼ぶ","道具の戻り値は文字列にして観察に入れる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import unittest

import agent


# {"責務":{"_scripted":"決めた出力を順に返すモデルを作る"},"引数":{"outs":"出力の一覧"},"戻り値":"generate 相当の関数"}
def _scripted(outs):
    items = list(outs)

    def generate(_prompt):
        return items.pop(0) if items else "FINAL: 終わり"
    return generate


class AgentEdgeTest(unittest.TestCase):
    # {"責務":{"test_max_steps_boundaries":"max_steps は 1 と 8 を通し、0・9・bool を拒否する"}}
    def test_max_steps_boundaries(self):
        gen = _scripted([])
        self.assertEqual(agent.run_flow("目標", gen, max_steps=1)["status"], "final")
        self.assertEqual(agent.run_flow("目標", _scripted(["none"] * 8), max_steps=8)["status"], "max_steps")
        for bad in (0, 9, True):
            with self.assertRaises(ValueError):
                agent.run_flow("目標", gen, max_steps=bad)

    # {"責務":{"test_non_object_action_is_an_observation_error":"ACTION が JSON の配列や文字列なら、観察に誤りを返して続ける"}}
    def test_non_object_action_is_an_observation_error(self):
        res = agent.call_tool('[1, 2]')
        self.assertFalse(res["ok"])
        self.assertIn("tool", res["observation"])
        self.assertFalse(agent.call_tool('"text"')["ok"])

    # {"責務":{"test_args_default_to_empty_dict":"args を省くと空の辞書で道具を呼ぶ"}}
    def test_args_default_to_empty_dict(self):
        seen = []

        def tool(args):
            seen.append(args)
            return "ok"
        res = agent.call_tool('{"tool": "probe"}', tools={"probe": tool})
        self.assertTrue(res["ok"])
        self.assertEqual(seen, [{}])

    # {"責務":{"test_tool_output_is_stringified":"道具の戻り値が文字列でなくても、文字列にして観察に入れる"}}
    def test_tool_output_is_stringified(self):
        res = agent.call_tool('{"tool": "num"}', tools={"num": lambda args: 42})
        self.assertTrue(res["ok"])
        self.assertEqual(res["observation"], "42")

    # {"責務":{"test_goal_length_boundary":"目標の字数の上限ちょうどは通し、超えると拒否する"}}
    def test_goal_length_boundary(self):
        ok = "a" * agent.MAX_GOAL
        self.assertEqual(agent.run_flow(ok, _scripted([]), max_steps=1)["status"], "final")
        with self.assertRaises(ValueError):
            agent.run_flow("a" * (agent.MAX_GOAL + 1), _scripted([]), max_steps=1)


if __name__ == "__main__":
    unittest.main()
