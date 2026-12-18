#!/usr/bin/env python3
# 学習画面の損失と評価の値の表示（W4・gui/learn/app.js）の接続を確かめる試験。
# {"責務":{"LearnEvalDisplayTest":"評価の完了の処理が直近の評価を覚え、進み具合の行（train-elapsed）の描画に渡すこと、その欄が画面（index.html）にあることを確かめる"},
#  "処理":["index.html に train-elapsed と eval-status の欄があるかを見る","app.js の評価の完了の処理が lastEval に結果を入れ、renderMetrics を呼ぶかを見る","renderMetrics が lastEval の損失を評価の文言にして train-elapsed に書くかを見る"],
#  "引数":[],"戻り値":[],"副作用":"読むだけ（ファイルは書かない）"}
import re
import unittest
from pathlib import Path

LEARN = Path(__file__).resolve().parents[2] / "gui" / "learn"


def read(name):
    return (LEARN / name).read_text(encoding="utf-8")


# {"責務":{"function_body":"app.js の中から、名前の関数の本体（次の関数定義の手前まで）を取り出す"},"引数":{"src":"app.js の全文","name":"関数名"},"戻り値":{"body":"関数の本体の文字列（見つからなければ空）"}}
def function_body(src, name):
    m = re.search(r"function " + re.escape(name) + r"\(\)\s*\{", src)
    if not m:
        return ""
    nxt = re.search(r"\n  (?:// [^\n]*\n  )*function \w+\(", src[m.end():])
    return src[m.end(): m.end() + nxt.start()] if nxt else src[m.end():]


class LearnEvalDisplayTest(unittest.TestCase):
    # {"責務":{"test_result_and_status_elements_exist":"評価の結果と学習の進み具合の欄が画面にあることを確かめる"}}
    def test_result_and_status_elements_exist(self):
        html = read("index.html")
        self.assertIn('id="train-elapsed"', html)
        self.assertIn('id="eval-status"', html)

    # {"責務":{"test_eval_completion_keeps_result_and_redraws":"評価の完了の処理が lastEval に結果を入れ、renderMetrics を呼ぶことを確かめる"}}
    def test_eval_completion_keeps_result_and_redraws(self):
        src = read("app.js")
        m = re.search(r'run\("evaluate".*?\n    \}\);', src, re.S)
        self.assertIsNotNone(m, "評価の run 呼び出しが見つからない")
        block = m.group(0)
        self.assertIn("lastEval = r", block)
        self.assertIn("renderMetrics()", block)

    # {"責務":{"test_render_metrics_shows_eval_loss":"renderMetrics が評価の損失と困惑度を文言にして train-elapsed に書くことを確かめる"}}
    def test_render_metrics_shows_eval_loss(self):
        src = read("app.js")
        body = function_body(src, "renderMetrics")
        self.assertIn("lastEval.loss", body)
        self.assertIn("perplexity", body)
        self.assertIn('getElementById("train-elapsed")', body)
        self.assertIn("evalText", body)


if __name__ == "__main__":
    unittest.main()
