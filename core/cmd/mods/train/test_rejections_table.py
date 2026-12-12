# seq2seq・embed_search・tool_select の拒否入力を表（データ駆動）でまとめた試験（U668）。
# {"責務":{"module":"空・型違い・範囲外・未知の名前の入力が、すべて ValueError になることを表で確かめる"}}
import json
import os
import shutil
import tempfile
import unittest

import embed_search
import seq2seq
import tool_select

TOOLS = [{"name": "weather", "description": "weather forecast"}, {"name": "calc", "description": "calculator"}]

# 表の各行は (名前, 引数) 。seq2seq_generate の model_dir は試験の中で差し込む。
GENERATE_CASES = [
    ("text が空", {"text": ""}),
    ("text が数値", {"text": 5}),
    ("text が None", {"text": None}),
    ("text に未知の文字", {"text": "abz"}),
    ("max_new_tokens が 0", {"text": "abc", "max_new_tokens": 0}),
    ("max_new_tokens が上限超え", {"text": "abc", "max_new_tokens": seq2seq.MAX_LEN + 1}),
    ("max_new_tokens が真偽値", {"text": "abc", "max_new_tokens": True}),
    ("max_new_tokens が文字列", {"text": "abc", "max_new_tokens": "3"}),
    ("max_new_tokens が小数", {"text": "abc", "max_new_tokens": 2.5}),
]
GENERATE_MODEL_CASES = [
    ("model_dir が空", {"model_dir": "", "text": "abc"}),
    ("model_dir が数値", {"model_dir": 3, "text": "abc"}),
    ("model_dir が存在しない", {"model_dir": "/nonexistent/seq2seq", "text": "abc"}),
]
TRAIN_CASES = [
    ("preset が未知", {"preset": "no_such_preset"}),
    ("preset が数値", {"preset": 7}),
    ("d_model が範囲外", {"d_model": 4}),
    ("n_head が割り切れない", {"d_model": 16, "n_head": 3}),
    ("n_layer が範囲外", {"n_layer": 9}),
    ("epochs が 0", {"epochs": 0}),
    ("batch_size が真偽値", {"batch_size": True}),
    ("lr が負", {"lr": -0.1}),
    ("lr が無限大", {"lr": float("inf")}),
    ("seed が小数", {"seed": 1.5}),
    ("out_dir が空", {"out_dir": ""}),
    ("dataset が無い", {"dataset": "/nonexistent/pairs.jsonl"}),
]
EMBED_SEARCH_CASES = [
    ("query が数値", {"query": 3}),
    ("query が None", {"query": None}),
    ("k が 0", {"query": "cat", "k": 0}),
    ("k が上限超え", {"query": "cat", "k": 51}),
    ("k が真偽値", {"query": "cat", "k": True}),
    ("k が文字列", {"query": "cat", "k": "3"}),
    ("k が小数", {"query": "cat", "k": 2.0}),
    ("k が負", {"query": "cat", "k": -1}),
]
EMBED_BUILD_CASES = [
    ("dim が下限未満", {"dim": 7}),
    ("dim が上限超え", {"dim": embed_search.MAX_DIM + 1}),
    ("dim が真偽値", {"dim": True}),
    ("dim が文字列", {"dim": "64"}),
    ("seed が小数", {"seed": 1.5}),
    ("seed が真偽値", {"seed": False}),
    ("out_dir が空", {"out_dir": ""}),
    ("dataset が数値", {"dataset": 5}),
    ("dataset が存在しない", {"dataset": "/nonexistent/docs.jsonl"}),
]
EMBED_ROWS_CASES = [
    ("文書が 0 件", ""),
    ("JSON でない行", "not json\n"),
    ("行が配列", "[1, 2]\n"),
    ("id が無い", json.dumps({"text": "x"}) + "\n"),
    ("id が真偽値", json.dumps({"id": True, "text": "x"}) + "\n"),
    ("id が配列", json.dumps({"id": [1], "text": "x"}) + "\n"),
    ("text が無い", json.dumps({"id": "a"}) + "\n"),
    ("text が数値", json.dumps({"id": "a", "text": 1}) + "\n"),
    ("text が長すぎる", json.dumps({"id": "a", "text": "x" * (embed_search.MAX_TEXT_CHARS + 1)}) + "\n"),
    ("id が重複", json.dumps({"id": "a", "text": "x"}) + "\n" + json.dumps({"id": "a", "text": "y"}) + "\n"),
]
SELECT_CASES = [
    ("question が空", ("", TOOLS), {}),
    ("question が空白だけ", ("   ", TOOLS), {}),
    ("question が数値", (5, TOOLS), {}),
    ("question が長すぎる", ("a" * (tool_select.MAX_QUESTION_CHARS + 1), TOOLS), {}),
    ("tools が文字列", ("q", "weather"), {}),
    ("tools が None", ("q", None), {}),
    ("道具が辞書でない", ("q", ["weather"]), {}),
    ("name が空", ("q", [{"name": "", "description": "d"}]), {}),
    ("name が空白だけ", ("q", [{"name": "  ", "description": "d"}]), {}),
    ("name が数値", ("q", [{"name": 1, "description": "d"}]), {}),
    ("name が無い", ("q", [{"description": "d"}]), {}),
    ("name が重複", ("q", TOOLS + TOOLS[:1]), {}),
    ("description が数値", ("q", [{"name": "a", "description": 1}]), {}),
    ("description が無い", ("q", [{"name": "a"}]), {}),
    ("k が 0", ("q", TOOLS), {"k": 0}),
    ("k が負", ("q", TOOLS), {"k": -2}),
    ("k が真偽値", ("q", TOOLS), {"k": True}),
    ("k が小数", ("q", TOOLS), {"k": 1.5}),
    ("k が文字列", ("q", TOOLS), {"k": "1"}),
]


# {"責務":{"RejectionsTableTest":"三つのモジュールの拒否入力を表で確かめる試験群"}}
class RejectionsTableTest(unittest.TestCase):
    # {"責務":{"setUpClass":"seq2seq の小さな成果物・学習データと、埋め込みの成果物を一度だけ作る"},"副作用":"一時フォルダに書く"}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.pairs = os.path.join(cls.tmp, "pairs.jsonl")
        with open(cls.pairs, "w", encoding="utf-8") as f:
            for s, t in [("abc", "cba"), ("aab", "baa")]:
                f.write(json.dumps({"input": s, "output": t}) + "\n")
        cls.s2s = os.path.join(cls.tmp, "s2s")
        seq2seq.seq2seq_train({"dataset": cls.pairs, "out_dir": cls.s2s, "epochs": 1, "d_model": 16})
        cls.docs = os.path.join(cls.tmp, "docs.jsonl")
        with open(cls.docs, "w", encoding="utf-8") as f:
            f.write(json.dumps({"id": "cat", "text": "the cat sat"}) + "\n")
        cls.emb = os.path.join(cls.tmp, "emb")
        embed_search.embed_build({"dataset": cls.docs, "out_dir": cls.emb})

    # {"責務":{"tearDownClass":"一時フォルダを消す"},"副作用":"一時フォルダを削除する"}
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # {"責務":{"test_seq2seq_generate_table":"seq2seq_generate の拒否入力の表を確かめる"}}
    def test_seq2seq_generate_table(self):
        for name, args in GENERATE_CASES:
            with self.subTest(name), self.assertRaises(ValueError):
                seq2seq.seq2seq_generate(dict(args, model_dir=self.s2s))
        for name, req in GENERATE_MODEL_CASES:
            with self.subTest(name), self.assertRaises(ValueError):
                seq2seq.seq2seq_generate(req)

    # {"責務":{"test_seq2seq_train_table":"seq2seq_train の拒否入力の表を確かめる"}}
    def test_seq2seq_train_table(self):
        for name, args in TRAIN_CASES:
            req = dict({"dataset": self.pairs, "out_dir": os.path.join(self.tmp, "t_out"), "epochs": 1}, **args)
            with self.subTest(name), self.assertRaises(ValueError):
                seq2seq.seq2seq_train(req)

    # {"責務":{"test_embed_search_table":"embed_search の拒否入力の表を確かめる"}}
    def test_embed_search_table(self):
        for name, args in EMBED_SEARCH_CASES:
            with self.subTest(name), self.assertRaises(ValueError):
                embed_search.embed_search(dict(args, model_dir=self.emb))
        with self.assertRaises(ValueError):
            embed_search.embed_search({"model_dir": os.path.join(self.tmp, "none"), "query": "cat"})

    # {"責務":{"test_embed_build_table":"embed_build の引数・文書の拒否入力の表を確かめる"}}
    def test_embed_build_table(self):
        for name, args in EMBED_BUILD_CASES:
            req = dict({"dataset": self.docs, "out_dir": os.path.join(self.tmp, "b_out")}, **args)
            with self.subTest(name), self.assertRaises(ValueError):
                embed_search.embed_build(req)
        for name, raw in EMBED_ROWS_CASES:
            path = os.path.join(self.tmp, "rows.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write(raw)
            with self.subTest(name), self.assertRaises(ValueError):
                embed_search.embed_build({"dataset": path, "out_dir": os.path.join(self.tmp, "r_out")})

    # {"責務":{"test_tool_select_table":"select_tool の拒否入力の表を確かめる"}}
    def test_tool_select_table(self):
        for name, (question, tools), kwargs in SELECT_CASES:
            with self.subTest(name), self.assertRaises(ValueError):
                tool_select.select_tool(question, tools, **kwargs)


if __name__ == "__main__":
    unittest.main()
