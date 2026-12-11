#!/usr/bin/env python3
# Strata による判断ラベル（strata_judge）の試験: 指示文の形、答えの照合（前後の句読点・大小文字）、
# 候補に無い答え・接続できない時の拒否。
# {"責務":{"StrataJudgeTest":"Strata の答えを候補のラベルに照らす規則と、拒否の経路を確かめる"},
#  "処理":["指示文の形と検査を確かめる","答えの照合（句読点・大小文字）を確かめる","候補外の答えと接続失敗を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ネットワーク":"なし（接続の試験は閉じたポートへ行い、失敗を確かめる）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import strata_judge  # noqa: E402


class StubClient:
    # {"責務":{"StubClient":"chat の答えを固定で返す代わりの Strata"},"フィールド":{"reply":"返す答え"}}

    def __init__(self, reply):
        self.reply = reply

    def chat(self, messages, max_tokens=None):
        # 指示文に候補が入っていることを確かめるため、受け取った messages を保存する
        self.messages = messages
        return self.reply


class StrataJudgeTest(unittest.TestCase):
    # {"責務":{"StrataJudgeTest":"判断ラベルの照合と拒否を確かめる"},
    #  "処理":["照合の成功例","照合の失敗例","接続の失敗"],"引数":[],"戻り値":[],"副作用":{"ネットワーク":"なし"}}

    def test_messages_list_the_candidates(self):
        # 指示文に候補が並び、文は user の message に入る
        msgs = strata_judge.build_messages("great", ["good", "bad"])
        self.assertIn("good, bad", msgs[0]["content"])
        self.assertEqual(msgs[1], {"role": "user", "content": "great"})

    def test_reply_is_matched_ignoring_case_and_punctuation(self):
        # 「Good。」のような答えでも、候補の good に一致する
        res = strata_judge.strata_judge({"text": "great", "labels": ["good", "bad"]}, client=StubClient("Good。"))
        self.assertEqual(res["label"], "good")
        self.assertEqual(res["reply"], "Good。")

    def test_reply_outside_candidates_is_refused(self):
        # 候補に無い答えは拒否する（自由な文章を判断ラベルにしない）
        with self.assertRaises(ValueError):
            strata_judge.strata_judge({"text": "great", "labels": ["good", "bad"]}, client=StubClient("I think it is good."))

    def test_ambiguous_match_is_refused(self):
        # 候補が大小文字だけ違う二つなら、一つに決められないので拒否
        with self.assertRaises(ValueError):
            strata_judge.pick_label("x", ["X", "x"])
        with self.assertRaises(ValueError):
            strata_judge.build_messages("t", ["a", "a"])

    def test_timeout_must_be_positive_and_finite(self):
        # timeout は正の有限な秒数だけ許す（負・0・inf・NaN は拒否、2 は通る）。検査は接続の前に行う（U371）
        for bad in (-1, 0, float("inf"), float("nan")):
            with self.subTest(timeout=bad), self.assertRaises(ValueError):
                strata_judge.strata_judge({"text": "great", "labels": ["good", "bad"], "timeout": bad})
        res = strata_judge.strata_judge({"text": "great", "labels": ["good", "bad"], "timeout": 2}, client=StubClient("bad"))
        self.assertEqual(res["label"], "bad")

    def test_unreachable_strata_is_a_value_error(self):
        # 閉じたポートへの接続は ValueError で返る（導入機の例外に依存しない）
        with self.assertRaises(ValueError):
            strata_judge.strata_judge({"text": "great", "labels": ["good", "bad"],
                                       "base_url": "http://127.0.0.1:9", "timeout": 2})


class StrataEvaluateTest(unittest.TestCase):
    # {"責務":{"StrataEvaluateTest":"Strata の評価（正解率・候補外の答えの数え方・接続失敗の扱い）を確かめる"},
    #  "処理":["正解と誤答の数を確かめる","候補外の答えを誤答として数え、件数を返すことを確かめる","接続の失敗は評価を止めることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "d.tsv"
        self.data.write_text("good\tgreat\nbad\tawful\ngood\tnice\nbad\tbroken\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_accuracy_counts_correct_answers(self):
        # 答えが常に good なら、good の二行だけ当たる（正解率 0.5）
        res = strata_judge.strata_evaluate({"dataset": str(self.data)}, client=StubClient("good"))
        self.assertEqual(res, {"accuracy": 0.5, "rows": 4, "unparsed": 0})

    def test_unmatched_answers_are_wrong_and_counted(self):
        # 候補に無い答えは誤答として数え、件数を返す（評価は止めない）
        res = strata_judge.strata_evaluate({"dataset": str(self.data)}, client=StubClient("maybe"))
        self.assertEqual(res["accuracy"], 0.0)
        self.assertEqual(res["unparsed"], 4)

    def test_unreachable_strata_stops_the_evaluation(self):
        # 接続の失敗は評価全体を止める
        with self.assertRaises(ValueError):
            strata_judge.strata_evaluate({"dataset": str(self.data), "base_url": "http://127.0.0.1:9", "timeout": 2})


if __name__ == "__main__":
    unittest.main()
