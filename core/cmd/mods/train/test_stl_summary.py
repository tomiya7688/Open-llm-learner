#!/usr/bin/env python3
# 三次元図面（STL）の要約の試験: 三角形の数、範囲、空の入力の拒否、バイナリ判定の拒否。
# {"責務":{"StlSummaryTest":"summarize_ascii が件数と範囲を正しく返し、不正な入力を ValueError にすることを確かめる"},
#  "処理":["二つの三角形の件数を確かめる","座標の最小・最大を確かめる","空の入力と solid で始まらない入力の拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stl_summary  # noqa: E402

# 二つの三角形からなる ASCII の STL（範囲は x -1..2、y 0..3、z -0.5..4）
SAMPLE = """solid sample
  facet normal 0 0 1
    outer loop
      vertex 0 0 0
      vertex 2 0 -0.5
      vertex 0 3 1
    endloop
  endfacet
  facet normal 0 0 -1
    outer loop
      vertex -1 1 4
      vertex 1 2 2
      vertex 0.5 0.5 1e0
    endloop
  endfacet
endsolid sample
"""


class StlSummaryTest(unittest.TestCase):
    # {"責務":{"StlSummaryTest":"STL 要約の試験"},"処理":["件数・範囲・拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_triangle_count(self):
        # {"責務":{"test_triangle_count":"頂点の数から三角形の数を数えることを確かめる"},"処理":["二つの三角形で 2 を返す","三角形が無い solid で 0 を返す"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(stl_summary.summarize_ascii(SAMPLE)["triangles"], 2)
        empty_solid = "solid nothing\nendsolid nothing\n"
        self.assertEqual(stl_summary.summarize_ascii(empty_solid)["triangles"], 0)

    def test_bounds(self):
        # {"責務":{"test_bounds":"x・y・z の最小と最大が全頂点から正しく求まることを確かめる"},"処理":["最小と最大を比べる"],"引数":[],"戻り値":[],"副作用":{}}
        result = stl_summary.summarize_ascii(SAMPLE)
        self.assertEqual(result["min"], {"x": -1.0, "y": 0.0, "z": -0.5})
        self.assertEqual(result["max"], {"x": 2.0, "y": 3.0, "z": 4.0})

    def test_empty_input_rejected(self):
        # {"責務":{"test_empty_input_rejected":"空の入力と空白だけの入力を ValueError にすることを確かめる"},"処理":["空文字と空白を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        for text in ("", "   \n\t "):
            with self.assertRaises(ValueError):
                stl_summary.summarize_ascii(text)

    def test_binary_rejected(self):
        # {"責務":{"test_binary_rejected":"先頭が solid で始まらない入力（バイナリ等）を ValueError にすることを確かめる"},"処理":["バイナリの先頭に似た文字列を渡す","solid で始まらない文字列を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        binary_like = "\x00\x01\x02binary header " + "\x7f" * 80
        with self.assertRaises(ValueError):
            stl_summary.summarize_ascii(binary_like)
        with self.assertRaises(ValueError):
            stl_summary.summarize_ascii("solidish\nfacet normal 0 0 1\n")

    def test_non_string_rejected(self):
        # {"責務":{"test_non_string_rejected":"文字列でない入力を ValueError にすることを確かめる"},"処理":["バイト列を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            stl_summary.summarize_ascii(SAMPLE.encode("ascii"))


if __name__ == "__main__":
    unittest.main()
