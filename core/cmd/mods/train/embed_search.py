# 埋め込み検索の Recipe。文字 n-gram をハッシュ空間に写したベクトルで、近い文書を返す。重みは使わない。
# {"責務":{"module":"文書を文字 n-gram のハッシュ埋め込み（L2 正規化）にして embed.json に保存し、質問との内積で上位を返す"},
#  "処理":["build: JSONL の文書を埋め込みにして id の一覧と共に保存する","search: 質問を同じ方法で埋め込み、内積の高い順に上位 k 件を返す"],
#  "補足":"学習は不要で決定的。重みを使う埋め込みや近似最近傍探索（ANN）は扱わない。ベクトルは JSON の数値で持つ。"}
import json
import math
import os
import zlib

import artifact_size

FORMAT = "open-llm-learner.embed"  # 成果物の形式名（embed.json の format）
FORMAT_VERSION = "1"
DEFAULT_DIM = 256
MAX_DIM = 4096
MIN_N = 2
MAX_N = 3
MAX_DOCS = 5000
MAX_TEXT_CHARS = 10000
DEFAULT_K = 5
MAX_K = 50


# {"責務":{"embed_text":"文字列を、文字 n-gram の出現数をハッシュ空間に写した L2 正規化ベクトルにする"},
#  "処理":["小文字にし空白を詰める","2〜3 文字の n-gram を crc32（種つき）で次元に写して数える","L2 正規化する（零ベクトルはそのまま）"],
#  "引数":{"text":"埋め込む文字列","dim":"次元","seed":"ハッシュの種（整数）"},
#  "戻り値":"長さ dim の浮動小数の一覧"}
def embed_text(text, dim=DEFAULT_DIM, seed=0):
    s = " ".join(text.lower().split())
    vec = [0.0] * dim
    for n in range(MIN_N, MAX_N + 1):
        for i in range(len(s) - n + 1):
            gram = "%d:%s" % (seed, s[i:i + n])
            vec[zlib.crc32(gram.encode("utf-8")) % dim] += 1.0
    norm = math.sqrt(sum(v * v for v in vec))
    if norm > 0:
        vec = [v / norm for v in vec]
    return vec


# {"責務":{"embed_build":"文書の JSONL から埋め込みの行列と id の一覧を作り、embed.json を out_dir に書く"},
#  "処理":["dataset の各行（id・text）を検証する","id の重複を拒否する","埋め込みを作って embed.json に保存する"],
#  "引数":{"req":"dataset（JSONL のパス）・out_dir・dim（既定 256）・seed（既定 0）を持つ辞書"},
#  "戻り値":"文書数・次元・out_dir・format",
#  "副作用":{"ファイル":"out_dir に embed.json を書く"},
#  "エラー":"ファイルが無い・文書が 0 件・id の重複・text が文字列でない・dim や seed が範囲外なら ValueError"}
def embed_build(req):
    path = req.get("dataset")
    out_dir = req.get("out_dir")
    if not isinstance(path, str) or not os.path.isfile(path):
        raise ValueError("dataset のファイルが見つかりません")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    dim = req.get("dim", DEFAULT_DIM)
    seed = req.get("seed", 0)
    if isinstance(dim, bool) or not isinstance(dim, int) or not 8 <= dim <= MAX_DIM:
        raise ValueError("dim は 8 以上 4096 以下の整数にしてください")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed は整数にしてください")
    ids = []
    seen = set()
    vectors = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                raise ValueError("JSONL の行が不正です")
            if not isinstance(row, dict) or "id" not in row:
                raise ValueError("各行は id と text を持つ辞書にしてください")
            doc_id, text = row["id"], row.get("text")
            if isinstance(doc_id, bool) or not isinstance(doc_id, (str, int)):
                raise ValueError("id は文字列または整数にしてください")
            if not isinstance(text, str):
                raise ValueError("text は文字列にしてください")
            if len(text) > MAX_TEXT_CHARS:
                raise ValueError("text は 10000 文字以内にしてください")
            if doc_id in seen:
                raise ValueError("id が重複しています: %s" % doc_id)
            seen.add(doc_id)
            ids.append(doc_id)
            vectors.append(embed_text(text, dim, seed))
            if len(ids) > MAX_DOCS:
                raise ValueError("文書は 5000 件以内にしてください")
    if not ids:
        raise ValueError("文書が 1 件もありません")
    os.makedirs(out_dir, exist_ok=True)
    body = {"format": FORMAT, "version": FORMAT_VERSION, "dim": dim, "seed": seed,
            "ids": ids, "vectors": vectors}
    with open(os.path.join(out_dir, "embed.json"), "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
    return {"docs": len(ids), "dim": dim, "out_dir": out_dir, "format": FORMAT}


# {"責務":{"_load":"embed.json を読み、形式・版・形を確かめて返す"},
#  "引数":{"model_dir":"embed.json のあるフォルダ"},"戻り値":"成果物の辞書",
#  "エラー":"無い・形式や版が違う・行列の形が合わないなら ValueError"}
def _load(model_dir):
    path = os.path.join(model_dir, "embed.json")
    if not os.path.isfile(path):
        raise ValueError("embed.json が見つかりません")
    doc = json.loads(artifact_size.read_artifact_text(path))
    if not isinstance(doc, dict) or doc.get("format") != FORMAT or doc.get("version") != FORMAT_VERSION:
        raise ValueError("embed.json の形式または版が違います")
    ids, vecs, dim = doc.get("ids"), doc.get("vectors"), doc.get("dim")
    if not isinstance(ids, list) or not isinstance(vecs, list) or len(ids) != len(vecs) \
            or not isinstance(dim, int) or not isinstance(doc.get("seed"), int):
        raise ValueError("embed.json の中身が不正です")
    if any(not isinstance(v, list) or len(v) != dim for v in vecs):
        raise ValueError("embed.json のベクトルの次元が合いません")
    return doc


# {"責務":{"embed_search":"質問文を埋め込み、内積（コサイン類似度）の高い順に上位 k 件の id と得点を返す"},
#  "処理":["成果物を読む","質問を同じ次元・種で埋め込む","内積を出し、得点の降順（同点は並びの早い順）で上位 k 件を返す"],
#  "引数":{"req":"model_dir・query（質問文）・k（1 から 50、既定 5）を持つ辞書"},
#  "戻り値":{"results":"id と score の一覧"},
#  "エラー":"成果物が不正・query が文字列でない・k が範囲外なら ValueError"}
def embed_search(req):
    doc = _load(req.get("model_dir", ""))
    query = req.get("query")
    if not isinstance(query, str):
        raise ValueError("query は文字列にしてください")
    k = req.get("k", DEFAULT_K)
    if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= MAX_K:
        raise ValueError("k は 1 から 50 の整数にしてください")
    q = embed_text(query, doc["dim"], doc["seed"])
    scores = [sum(a * b for a, b in zip(q, v)) for v in doc["vectors"]]
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))[:k]
    return {"results": [{"id": doc["ids"][i], "score": scores[i]} for i in order]}
