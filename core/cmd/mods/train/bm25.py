# BM25 の検索 Recipe。学習は文書の語の出現数を数えるだけで、神経の重みを使わない。
# {"責務":{"module":"文書の語の出現数と長さを bm25.json に保存し、検索語の得点（BM25）で文書を並べる"},
#  "処理":["build: 1 行 1 文書を読み、語ごとの出現数と文書の長さを数える","search: 検索語ごとの idf と文書の tf を合わせて得点を出し、上位を返す"],
#  "補足":"語は単語文字の連なりで区切り、空白の無い日本語は文字ごとに分ける。形態素解析や同義語は扱わない。"}
import json

import artifact_size
import math
import os
import re

FORMAT = "open-llm-learner.bm25"  # 成果物の形式名（bm25.json の format）
FORMAT_VERSION = "1"
MAX_DOCS = 10000
MAX_QUERY_TERMS = 50
MAX_TOP_K = 20
MAX_DOC_BYTES = 10000


# {"責務":{"_terms":"文字列を小文字にし、単語文字の連なりを語の一覧にする"},
#  "引数":{"text":"語に分ける文字列"},"戻り値":"語の一覧（出現順）"}
def _terms(text):
    out = []
    for run in re.findall(r"\w+", text.lower()):
        # 空白で区切られない日本語（かな・漢字）の連なりは、文字ごとの語に分ける
        if any(ord(c) >= 0x3040 for c in run):
            out.extend(c for c in run if c.isalnum() or ord(c) >= 0x3040)
        else:
            out.append(run)
    return out


# {"責務":{"bm25_build":"文書（1 行 1 文書）から語の出現数と長さを数え、bm25.json を out_dir に書く"},
#  "処理":["dataset の行を文書として読む（空行は除く）","文書ごとの語の出現数と長さを数える","平均の長さと文書数を足して bm25.json に書く"],
#  "引数":{"req":"dataset（テキストのパス）・out_dir・k1（既定 1.5）・b（既定 0.75）を持つ辞書"},
#  "戻り値":"文書数と out_dir",
#  "副作用":{"ファイル":"out_dir に bm25.json を書く"},
#  "エラー":"データが無い・文書が 0 件・上限超え・k1 や b の範囲外は ValueError"}
def bm25_build(req):
    path = req.get("dataset")
    out_dir = req.get("out_dir")
    if not isinstance(path, str) or not os.path.isfile(path):
        raise ValueError("dataset のファイルが見つかりません")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    k1 = req.get("k1", 1.5)
    b = req.get("b", 0.75)
    if not isinstance(k1, (int, float)) or not 0 <= k1 <= 10:
        raise ValueError("k1 は 0 以上 10 以下にしてください")
    if not isinstance(b, (int, float)) or not 0 <= b <= 1:
        raise ValueError("b は 0 以上 1 以下にしてください")
    docs = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if len(line.encode("utf-8")) > MAX_DOC_BYTES:
                raise ValueError("文書が 10000 バイトを超えています")
            docs.append(line)
            if len(docs) > MAX_DOCS:
                raise ValueError("文書は 10000 件以内にしてください")
    if not docs:
        raise ValueError("文書が 1 件もありません")
    tables = []
    lengths = []
    for doc in docs:
        terms = _terms(doc)
        counts = {}
        for t in terms:
            counts[t] = counts.get(t, 0) + 1
        tables.append(counts)
        lengths.append(len(terms))
    avgdl = sum(lengths) / len(docs) or 1.0
    os.makedirs(out_dir, exist_ok=True)
    body = {"format": FORMAT, "version": FORMAT_VERSION, "k1": float(k1), "b": float(b),
            "avgdl": avgdl, "docs": [{"text": d, "len": n, "tf": c}
                                     for d, n, c in zip(docs, lengths, tables)]}
    with open(os.path.join(out_dir, "bm25.json"), "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
    return {"docs": len(docs), "out_dir": out_dir, "format": FORMAT}


# {"責務":{"_load":"bm25.json を読み、形式を確かめて返す"},
#  "引数":{"model_dir":"bm25.json のあるフォルダ"},"戻り値":"成果物の辞書",
#  "エラー":"無い・形式が違うなら ValueError"}
def _load(model_dir):
    path = os.path.join(model_dir, "bm25.json")
    if not os.path.isfile(path):
        raise ValueError("bm25.json が見つかりません")
    doc = json.loads(artifact_size.read_artifact_text(path))
    if doc.get("format") != FORMAT or doc.get("version") != FORMAT_VERSION:
        raise ValueError("bm25.json の形式または版が違います")
    return doc


# {"責務":{"bm25_search":"検索語で文書を BM25 の得点の高い順に上位 top_k 件返す"},
#  "処理":["検索語を語に分け、空や上限超えを拒否する","語ごとの文書頻度から idf を出す","文書ごとに BM25 の得点を足す","得点の高い順（同点は番号の小さい順）で上位を返す"],
#  "引数":{"req":"model_dir・query（検索語）・top_k（1 から 20、既定 5）を持つ辞書"},
#  "戻り値":{"results":"doc（文書の番号）・score・text の一覧"},
#  "エラー":"検索語が空・上限超え・top_k が範囲外なら ValueError"}
def bm25_search(req):
    doc = _load(req.get("model_dir", ""))
    query = req.get("query")
    if not isinstance(query, str):
        raise ValueError("query は文字列にしてください")
    terms = list(dict.fromkeys(_terms(query)))
    if not terms:
        raise ValueError("検索語を入れてください")
    if len(terms) > MAX_QUERY_TERMS:
        raise ValueError("検索語は 50 語以内にしてください")
    top_k = req.get("top_k", 5)
    # bool は int の下位型なので、True（1）と False（0）を数として通さないために先に除く
    if isinstance(top_k, bool) or not isinstance(top_k, int) or not 1 <= top_k <= MAX_TOP_K:
        raise ValueError("top_k は 1 から 20 の整数にしてください")
    docs = doc["docs"]
    n = len(docs)
    k1, b, avgdl = doc["k1"], doc["b"], doc["avgdl"]
    scores = [0.0] * n
    for t in terms:
        df = sum(1 for d in docs if t in d["tf"])
        if df == 0:
            continue
        idf = math.log((n - df + 0.5) / (df + 0.5) + 1)
        for i, d in enumerate(docs):
            tf = d["tf"].get(t, 0)
            if tf:
                norm = tf + k1 * (1 - b + b * d["len"] / avgdl)
                scores[i] += idf * tf * (k1 + 1) / norm
    ranked = sorted((i for i in range(n) if scores[i] > 0), key=lambda i: (-scores[i], i))[:top_k]
    return {"results": [{"doc": i, "score": scores[i], "text": docs[i]["text"]} for i in ranked]}
