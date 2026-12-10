#!/usr/bin/env python3
# 入出力の補正層（U263）の試験。停止文字列・空白・最大字数・規則の拒否を確かめる。
# {"責務":{"PostprocessTest":"補正の規則が期待どおり働き、不正な規則を拒否することを確かめる"},
#  "処理":["出力の停止文字列で切ることを見る","行末の空白・空行・最大字数を見る","入力の正規化を見る","不正な規則を拒否する"],
#  "引数":[],"戻り値":[],"副作用":"なし"}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import postprocess  # noqa: E402


class PostprocessTest(unittest.TestCase):
    # {"責務":{"PostprocessTest":"補正の規則を確かめる"},"処理":["各規則の結果を比べる"],"引数":[],"戻り値":[]}

    def test_stop_cuts_at_first_occurrence(self):
        # 停止文字列の手前で切り、切ったことを返す
        r = postprocess.correct_output("answer one\n\nUser: next", {"stop": ["\nUser:"]})
        self.assertEqual(r, {"text": "answer one", "cut": True})

    def test_no_stop_keeps_text(self):
        # 停止文字列が無ければ切らない
        r = postprocess.correct_output("hello", {"stop": ["##"]})
        self.assertEqual(r, {"text": "hello", "cut": False})

    def test_trailing_spaces_and_blank_lines(self):
        # 行末の空白を取り、連続する空行を 1 つにまとめる
        r = postprocess.correct_output("a  \n\n\n\nb   ")
        self.assertEqual(r["text"], "a\n\nb")

    def test_max_chars(self):
        # 最大字数で切る（0 は制限なし）
        self.assertEqual(postprocess.correct_output("abcdef", {"max_chars": 3})["text"], "abc")
        self.assertEqual(postprocess.correct_output("abcdef", {"max_chars": 0})["text"], "abcdef")

    def test_input_normalizes(self):
        # 改行を LF に揃え、NFC に正規化し、前後の空白を取る
        self.assertEqual(postprocess.correct_input("  が\r\nx  "), "が\nx")

    def test_postprocess_modes(self):
        # mode は input か output だけで、それ以外は拒否する
        self.assertEqual(postprocess.postprocess({"mode": "input", "text": " a "}), {"text": "a"})
        with self.assertRaises(ValueError):
            postprocess.postprocess({"mode": "other", "text": "a"})

    def test_refuses_bad_rules(self):
        # 未知の鍵、型・範囲の誤り、非文字列の入力を拒否する
        bad = [{"unknown": 1}, {"strip": "yes"}, {"stop": "x"}, {"stop": [""]}, {"max_chars": -1},
               {"max_chars": True}, {"max_chars": 100001}]
        for rules in bad:
            with self.subTest(rules=rules), self.assertRaises(ValueError):
                postprocess.correct_output("a", rules)
        with self.assertRaises(ValueError):
            postprocess.correct_input(3)


if __name__ == "__main__":
    unittest.main()
