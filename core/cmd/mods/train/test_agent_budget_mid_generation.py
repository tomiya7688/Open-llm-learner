# 一回の生成の途中でも時間の予算（max_seconds）を守ることの試験（U640）。
import os
import tempfile
import time
import unittest

import agent
import ngram

TOKEN_SLEEP = 0.02  # 一字ごとの待ち（秒）。全体でも 1 秒を超えない


# {"責務":{"make_slow":"一字ごとに眠る偽の生成関数を作る"},"引数":{"tokens":"字数","calls":"呼ばれた回数を数える一要素のリスト","finished":"最後まで生成できた回数を数えるリスト"},"戻り値":"deadline を受け取る生成関数"}
def make_slow(tokens, calls, finished):
    # {"責務":{"slow":"字の間で期限を確かめる偽の生成"},"引数":{"prompt":"入力","deadline":"期限（省略可）"},"戻り値":"FINAL 行","エラー":"期限超過は BudgetExceeded"}
    def slow(prompt, deadline=None):
        calls[0] += 1
        for _ in range(tokens):
            time.sleep(TOKEN_SLEEP)
            if deadline is not None and time.monotonic() > deadline:
                raise agent.BudgetExceeded("途中で予算を超えた")
        finished[0] += 1
        return "FINAL: done"

    return slow


class MidGenerationBudgetTest(unittest.TestCase):
    # {"責務":{"test_budget_stops_during_generation":"予算 0.05 秒は、20 字（0.4 秒）の生成を途中で止め、状態が budget になる"}}
    def test_budget_stops_during_generation(self):
        calls, finished = [0], [0]
        started = time.monotonic()
        res = agent.run_flow("x", make_slow(20, calls, finished), max_steps=4, tools={}, max_seconds=0.05)
        elapsed = time.monotonic() - started
        self.assertEqual(res["status"], "budget")
        self.assertIsNone(res["answer"])
        self.assertEqual(calls[0], 1)
        self.assertEqual(finished[0], 0)  # 最後まで生成していない
        self.assertLess(elapsed, 0.3)  # 全体（0.4 秒）より十分早く止まる

    # {"責務":{"test_no_budget_runs_full":"max_seconds が無ければ、最後まで生成して final になる"}}
    def test_no_budget_runs_full(self):
        calls, finished = [0], [0]
        res = agent.run_flow("x", make_slow(10, calls, finished), max_steps=4, tools={})
        self.assertEqual(res["status"], "final")
        self.assertEqual(res["answer"], "done")
        self.assertEqual(finished[0], 1)

    # {"責務":{"test_ample_budget_completes":"十分な予算なら最後まで生成する"}}
    def test_ample_budget_completes(self):
        calls, finished = [0], [0]
        res = agent.run_flow("x", make_slow(3, calls, finished), max_steps=4, tools={}, max_seconds=30)
        self.assertEqual(res["status"], "final")
        self.assertEqual(finished[0], 1)

    # {"責務":{"test_legacy_generate_unchanged":"deadline を受け取らない従来の生成関数も、予算付きで動く"}}
    def test_legacy_generate_unchanged(self):
        res = agent.run_flow("x", lambda p: "FINAL: ok", max_steps=2, tools={}, max_seconds=5)
        self.assertEqual(res["status"], "final")
        self.assertEqual(res["answer"], "ok")

    # {"責務":{"test_call_generate_passes_deadline_only_when_accepted":"call_generate は deadline を受け取れる関数にだけ期限を渡す"}}
    def test_call_generate_passes_deadline_only_when_accepted(self):
        seen = []
        agent.call_generate("p", lambda prompt, deadline=None: seen.append(deadline) or "a", 12.5)
        agent.call_generate("p", lambda prompt, deadline=None: seen.append(deadline) or "a", None)
        self.assertEqual(seen, [12.5, None])
        self.assertEqual(agent.call_generate("p", lambda prompt: "b", 12.5), "b")


class NgramDeadlineTest(unittest.TestCase):
    # {"責務":{"setUp":"小さな N-gram の成果物を一時ディレクトリへ作る"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(self.tmp.name, "data.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabcabc " * 50)
        self.model = os.path.join(self.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": self.model, "order": 3})

    # {"責務":{"tearDown":"一時ディレクトリを消す"}}
    def tearDown(self):
        self.tmp.cleanup()

    # {"責務":{"test_past_deadline_raises":"期限が過ぎていれば ngram_generate は GenerateTimeout を送出する"}}
    def test_past_deadline_raises(self):
        req = {"model_dir": self.model, "prompt": "ab", "max_new_tokens": 50, "seed": 1,
               "deadline": time.monotonic() - 1}
        with self.assertRaises(ngram.GenerateTimeout):
            ngram.ngram_generate(req)

    # {"責務":{"test_future_deadline_same_as_none":"遠い期限は、期限なしと同じ出力になる"}}
    def test_future_deadline_same_as_none(self):
        base = {"model_dir": self.model, "prompt": "ab", "max_new_tokens": 30, "seed": 1}
        plain = ngram.ngram_generate(dict(base))
        timed = ngram.ngram_generate(dict(base, deadline=time.monotonic() + 60))
        self.assertEqual(plain, timed)

    # {"責務":{"test_agent_run_budget_with_real_ngram":"agent_run は、実際の N-gram の生成でも予算の超過を budget にする"}}
    def test_agent_run_budget_with_real_ngram(self):
        res = agent.agent_run({"goal": "x", "model_dir": self.model, "max_new_tokens": 256,
                               "max_seconds": 1e-9})
        self.assertEqual(res["status"], "budget")


if __name__ == "__main__":
    unittest.main()
