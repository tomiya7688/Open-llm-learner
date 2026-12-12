# 線形の順位付け（ranker）と BM25 の境界・拒否の試験（U656）。空の候補、未学習の成果物、不正な top_k を確かめる。
# {"責務":{"module":"ranker と bm25 の空の入力・未学習の成果物・範囲外の top_k が、現状どおり ValueError か空の結果になることを確かめる"},
#  "処理":["空の候補・空の文書・空のデータを拒否するか確かめる","未学習の成果物（ファイルが無い）を呼ぶと ValueError になるか確かめる","bm25 の top_k の範囲外と境界（1 と 20）を確かめる"],
#  "補足":"ranker には top_k の引数が無いので、top_k の試験は bm25 だけに置く。既存の試験（test_ranker・test_bm25）は書き換えない。"}
import os
import tempfile
import unittest

import bm25
import ranker

PAIRS = [
    "猫の餌 は何\t天気予報\t0",
    "猫の餌 は何\t猫の餌の種類\t1",
    "犬の散歩 コース\t犬の散歩道\t1",
    "犬の散歩 コース\t株価\t0",
]


# {"責務":{"_write":"テキストを一時フォルダのファイルに書き、そのパスを返す"},
#  "引数":{"lines":"書く行の一覧","name":"ファイル名"},"戻り値":"ファイルのパス"}
def _write(lines, name="data.txt"):
    d = tempfile.mkdtemp()
    path = os.path.join(d, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


# {"責務":{"_trained_ranker":"PAIRS で学習した ranker の成果物のフォルダを作る"},
#  "戻り値":"ranker.json のあるフォルダのパス"}
def _trained_ranker():
    out = os.path.join(tempfile.mkdtemp(), "model")
    ranker.ranker_train({"dataset": _write(PAIRS, "pairs.tsv"), "out_dir": out, "epochs": 3})
    return out


# {"責務":{"_bm25_model":"文書の一覧から bm25 の成果物のフォルダを作る"},
#  "引数":{"lines":"文書の一覧"},"戻り値":"bm25.json のあるフォルダのパス"}
def _bm25_model(lines):
    out = os.path.join(tempfile.mkdtemp(), "model")
    bm25.bm25_build({"dataset": _write(lines, "docs.txt"), "out_dir": out})
    return out


# {"責務":{"RankerEdgeTest":"ranker の空の候補・未学習の成果物・空のデータの拒否を確かめる"}}
class RankerEdgeTest(unittest.TestCase):

    # {"責務":{"test_empty_candidates_are_refused":"候補が空の一覧・空の文字列を含む一覧は ValueError になる"},
    #  "処理":["候補が空の一覧を渡す","空の文字列を含む一覧を渡す"],"エラー":"ValueError"}
    def test_empty_candidates_are_refused(self):
        out = _trained_ranker()
        for cands in [[], [""], ["ok", ""], None, "猫"]:
            with self.subTest(cands=cands), self.assertRaises(ValueError):
                ranker.ranker_rank({"model_dir": out, "query": "猫", "candidates": cands})

    # {"責務":{"test_blank_or_too_long_query_is_refused":"空白だけの問い・1000 文字を超える問いは ValueError、1000 文字ちょうどは通る"},
    #  "処理":["空白だけの問いを渡す","1001 文字の問いを渡す","1000 文字の問いを渡して件数を確かめる"],"エラー":"ValueError"}
    def test_blank_or_too_long_query_is_refused(self):
        out = _trained_ranker()
        for query in ["   ", "a" * 1001]:
            with self.subTest(query=query[:5]), self.assertRaises(ValueError):
                ranker.ranker_rank({"model_dir": out, "query": query, "candidates": ["a"]})
        res = ranker.ranker_rank({"model_dir": out, "query": "a" * 1000, "candidates": ["a"]})
        self.assertEqual(len(res["ranked"]), 1)

    # {"責務":{"test_untrained_ranker_raises":"成果物（ranker.json）の無いフォルダを rank と evaluate に渡すと ValueError になる"},
    #  "処理":["空のフォルダを作る","rank と evaluate を呼ぶ"],"エラー":"ValueError"}
    def test_untrained_ranker_raises(self):
        empty = tempfile.mkdtemp()
        with self.assertRaises(ValueError):
            ranker.ranker_rank({"model_dir": empty, "query": "猫", "candidates": ["猫"]})
        with self.assertRaises(ValueError):
            ranker.ranker_evaluate({"model_dir": empty, "dataset": _write(PAIRS, "pairs.tsv")})

    # {"責務":{"test_evaluate_refuses_empty_dataset":"データが空行だけなら evaluate は ValueError になる"},
    #  "処理":["空行だけのデータを作る","evaluate を呼ぶ"],"エラー":"ValueError"}
    def test_evaluate_refuses_empty_dataset(self):
        out = _trained_ranker()
        with self.assertRaises(ValueError):
            ranker.ranker_evaluate({"model_dir": out, "dataset": _write(["", "  "], "blank.tsv")})

    # {"責務":{"test_evaluate_without_positive_refuses":"正解の候補が 1 件も無いデータは evaluate が ValueError になる"},
    #  "処理":["正解が 0 だけのデータを作る","evaluate を呼ぶ"],"エラー":"ValueError"}
    def test_evaluate_without_positive_refuses(self):
        out = _trained_ranker()
        with self.assertRaises(ValueError):
            ranker.ranker_evaluate({"model_dir": out, "dataset": _write(["猫\t犬\t0", "猫\t鳥\t0"], "neg.tsv")})


# {"責務":{"Bm25EdgeTest":"bm25 の空の入力・未学習の成果物・範囲外の top_k の拒否と、top_k の境界を確かめる"}}
class Bm25EdgeTest(unittest.TestCase):

    # {"責務":{"test_empty_documents_are_refused":"文書が 1 件も無いデータ（空ファイル・空白だけの行）は build が ValueError になる"},
    #  "処理":["空ファイルと空白だけの行のファイルで build を呼ぶ"],"エラー":"ValueError"}
    def test_empty_documents_are_refused(self):
        for lines in [[], ["   ", "\t"]]:
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                bm25.bm25_build({"dataset": _write(lines, "d.txt"), "out_dir": os.path.join(tempfile.mkdtemp(), "m")})

    # {"責務":{"test_missing_dataset_is_refused":"データのファイルが無いと build は ValueError になる"},
    #  "処理":["存在しないパスで build を呼ぶ"],"エラー":"ValueError"}
    def test_missing_dataset_is_refused(self):
        with self.assertRaises(ValueError):
            bm25.bm25_build({"dataset": os.path.join(tempfile.mkdtemp(), "none.txt"),
                             "out_dir": os.path.join(tempfile.mkdtemp(), "m")})

    # {"責務":{"test_too_long_document_is_refused":"1 文書が 10000 バイトを超えると build は ValueError になる"},
    #  "処理":["10001 バイトの文書で build を呼ぶ"],"エラー":"ValueError"}
    def test_too_long_document_is_refused(self):
        with self.assertRaises(ValueError):
            bm25.bm25_build({"dataset": _write(["a" * 10001], "long.txt"),
                             "out_dir": os.path.join(tempfile.mkdtemp(), "m")})

    # {"責務":{"test_untrained_bm25_raises":"bm25.json の無いフォルダを search に渡すと ValueError になる"},
    #  "処理":["空のフォルダで search を呼ぶ"],"エラー":"ValueError"}
    def test_untrained_bm25_raises(self):
        with self.assertRaises(ValueError):
            bm25.bm25_search({"model_dir": tempfile.mkdtemp(), "query": "cat"})

    # {"責務":{"test_query_without_terms_is_refused":"語が 1 つも取れない問い（記号だけ・None）は ValueError になる"},
    #  "処理":["記号だけの問いと None の問いを渡す"],"エラー":"ValueError"}
    def test_query_without_terms_is_refused(self):
        out = _bm25_model(["cat", "dog"])
        for query in ["!!!", "。、", None]:
            with self.subTest(query=query), self.assertRaises(ValueError):
                bm25.bm25_search({"model_dir": out, "query": query})

    # {"責務":{"test_too_many_query_terms_is_refused":"重複を除いて 50 語を超える問いは ValueError になる"},
    #  "処理":["51 語の問いを渡す"],"エラー":"ValueError"}
    def test_too_many_query_terms_is_refused(self):
        out = _bm25_model(["cat"])
        query = " ".join(f"w{i}" for i in range(51))
        with self.assertRaises(ValueError):
            bm25.bm25_search({"model_dir": out, "query": query})

    # {"責務":{"test_top_k_out_of_range_is_refused":"top_k が負・文字列・小数・21 以上・None なら ValueError になる"},
    #  "処理":["範囲外・型違いの top_k を順に渡す"],"エラー":"ValueError"}
    def test_top_k_out_of_range_is_refused(self):
        out = _bm25_model(["cat", "cat dog", "cat cat"])
        for top_k in [-1, "5", 2.0, 21, None]:
            with self.subTest(top_k=top_k), self.assertRaises(ValueError):
                bm25.bm25_search({"model_dir": out, "query": "cat", "top_k": top_k})

    # {"責務":{"test_top_k_bool_is_refused":"top_k に True と False を渡すと、数の 1 や 0 として扱わず ValueError になる"},
    #  "処理":["True と False を top_k に渡して検索する"],"エラー":"ValueError"}
    def test_top_k_bool_is_refused(self):
        out = _bm25_model(["cat", "cat dog", "cat cat"])
        for top_k in [True, False]:
            with self.subTest(top_k=top_k), self.assertRaises(ValueError):
                bm25.bm25_search({"model_dir": out, "query": "cat", "top_k": top_k})

    # {"責務":{"test_top_k_boundaries_are_accepted":"top_k が 1 のときは 1 件、20 のときは一致の件数まで返す"},
    #  "処理":["top_k を 1 と 20 にして検索する","件数を確かめる"]}
    def test_top_k_boundaries_are_accepted(self):
        out = _bm25_model(["cat", "cat dog", "cat cat", "bird"])
        self.assertEqual(len(bm25.bm25_search({"model_dir": out, "query": "cat", "top_k": 1})["results"]), 1)
        self.assertEqual(len(bm25.bm25_search({"model_dir": out, "query": "cat", "top_k": 20})["results"]), 3)


if __name__ == "__main__":
    unittest.main()
