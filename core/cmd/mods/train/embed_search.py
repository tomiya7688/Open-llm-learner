# 埋め込み検索の Recipe。文字 n-gram をハッシュ空間に写したベクトルで、近い文書を返す。重みは使わない。
# {"責務":{"module":"文書を文字 n-gram のハッシュ埋め込み（L2 正規化）にして embed.json に保存し、質問との内積で上位を返す"},
#  "処理":["build: JSONL の文書を埋め込みにして id の一覧と共に保存する","search: 質問を同じ方法で埋め込み、内積の高い順に上位 k 件を返す"],
#  "補足":"学習は不要で決定的。重みを使う埋め込みは扱わない。ベクトルは JSON の数値で持ち、npy（numpy 形式）でも保存・読み戻しできる。近似最近傍探索（ANN）は ann 指定時だけ使い、既定は全件走査。"}
import json
import math
import os
import random
import zlib

import numpy as np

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
NPY_FILE = "embed.npy"  # 埋め込み行列の npy ファイル名
ANN_MIN_DOCS = 200  # 近似経路を使う最小の文書数（これ未満は全件走査）
ANN_DEFAULT_SEED = 0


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
#  "戻り値":"文書数・次元・out_dir・format（npy 指定時は npy のファイル名も）",
#  "副作用":{"ファイル":"out_dir に embed.json を書く。req の npy が真なら embed.npy も書く"},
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
    result = {"docs": len(ids), "dim": dim, "out_dir": out_dir, "format": FORMAT}
    if req.get("npy"):
        save_npy(out_dir, vectors)
        result["npy"] = NPY_FILE
    return result


# {"責務":{"save_npy":"埋め込み行列を np.save で out_dir/embed.npy に保存する"},
#  "処理":["行列を float64 の 2 次元配列にする","np.save（allow_pickle は保存側に無いので配列のみ）で書く"],
#  "引数":{"out_dir":"保存先フォルダ","vectors":"行ごとのベクトルの一覧"},
#  "戻り値":"書いたファイルのパス",
#  "副作用":{"ファイル":"embed.npy を書く"},
#  "エラー":"行列が空・行の長さが揃わない場合は ValueError"}
def save_npy(out_dir, vectors):
    if not vectors or any(len(v) != len(vectors[0]) for v in vectors):
        raise ValueError("npy に保存する行列の形が不正です")
    arr = np.asarray(vectors, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[1] == 0:
        raise ValueError("npy に保存する行列の形が不正です")
    path = os.path.join(out_dir, NPY_FILE)
    np.save(path, arr, allow_pickle=False)
    return path


# {"責務":{"load_npy":"embed.npy を np.load（allow_pickle=False）で読み、embed.json の行数・次元・版と照合して返す"},
#  "処理":["embed.json を _load で検査する","npy を読む（壊れていれば拒否）","形状（行数・次元）と dtype を embed.json と照合する","値が有限かも確かめる"],
#  "引数":{"model_dir":"embed.json と embed.npy のあるフォルダ"},
#  "戻り値":"行ごとのベクトル（浮動小数の一覧）の一覧",
#  "エラー":"npy が無い・壊れている・pickle を含む・形状や dtype が合わない・非有限値を含むなら ValueError"}
def load_npy(model_dir):
    doc = _load(model_dir)
    path = os.path.join(model_dir, NPY_FILE)
    if not os.path.isfile(path):
        raise ValueError("embed.npy が見つかりません")
    try:
        arr = np.load(path, allow_pickle=False)
    except Exception:
        raise ValueError("embed.npy を読めません（壊れています）")
    if not isinstance(arr, np.ndarray) or arr.dtype != np.float64 or arr.ndim != 2:
        raise ValueError("embed.npy の形式が不正です")
    if arr.shape != (len(doc["ids"]), doc["dim"]):
        raise ValueError("embed.npy の形状が embed.json と合いません")
    if not np.isfinite(arr).all():
        raise ValueError("embed.npy に有限でない値があります")
    return arr.tolist()


# {"責務":{"_ann_candidates":"文書を乱択の代表（重心）で分割し、質問に近い分割の文書だけを候補として返す"},
#  "処理":["種つきの乱数で代表を文書から選ぶ","各文書を内積が最大の代表の分割に入れる","質問と代表の内積が高い順に nprobe 個の分割の文書を集める"],
#  "引数":{"vectors":"文書ベクトルの一覧","q":"質問ベクトル","seed":"乱数の種","nprobe":"調べる分割数（None なら分割数の 1/3 以上）"},
#  "戻り値":"候補の文書番号の一覧（昇順）"}
def _ann_candidates(vectors, q, seed, nprobe=None):
    n = len(vectors)
    nlist = max(2, int(math.sqrt(n)))
    rng = random.Random(seed)
    centers = [vectors[i] for i in sorted(rng.sample(range(n), nlist))]
    buckets = [[] for _ in range(nlist)]
    for i, v in enumerate(vectors):
        best = max(range(nlist), key=lambda c: (sum(a * b for a, b in zip(v, centers[c])), -c))
        buckets[best].append(i)
    if nprobe is None:
        nprobe = max(2, (nlist + 2) // 3)
    nprobe = min(nprobe, nlist)
    ranked = sorted(range(nlist), key=lambda c: (-sum(a * b for a, b in zip(q, centers[c])), c))
    cand = []
    for c in ranked[:nprobe]:
        cand.extend(buckets[c])
    return sorted(cand)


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
#  "引数":{"req":"model_dir・query（質問文）・k（1 から 50、既定 5）を持つ辞書。任意で source（\"npy\" なら embed.npy から読む）・ann（真なら近似経路）・ann_seed・ann_nprobe"},
#  "戻り値":{"results":"id と score の一覧"},
#  "補足":"ann が真でも文書数が ANN_MIN_DOCS 未満なら全件走査。近似は候補を絞った後に正確な内積で採点する",
#  "エラー":"成果物が不正・query が文字列でない・k が範囲外・source や ann 系の値が不正なら ValueError"}
def embed_search(req):
    doc = _load(req.get("model_dir", ""))
    query = req.get("query")
    if not isinstance(query, str):
        raise ValueError("query は文字列にしてください")
    k = req.get("k", DEFAULT_K)
    if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= MAX_K:
        raise ValueError("k は 1 から 50 の整数にしてください")
    source = req.get("source", "json")
    if source not in ("json", "npy"):
        raise ValueError("source は json か npy にしてください")
    vectors = load_npy(req.get("model_dir", "")) if source == "npy" else doc["vectors"]
    q = embed_text(query, doc["dim"], doc["seed"])
    ann_seed = req.get("ann_seed", ANN_DEFAULT_SEED)
    nprobe = req.get("ann_nprobe")
    if isinstance(ann_seed, bool) or not isinstance(ann_seed, int):
        raise ValueError("ann_seed は整数にしてください")
    if nprobe is not None and (isinstance(nprobe, bool) or not isinstance(nprobe, int) or nprobe < 1):
        raise ValueError("ann_nprobe は 1 以上の整数にしてください")
    if req.get("ann") and len(vectors) >= ANN_MIN_DOCS:
        # 近似経路: 候補だけを正確な内積で採点する
        cand = _ann_candidates(vectors, q, ann_seed, nprobe)
    else:
        cand = range(len(vectors))
    scores = {i: sum(a * b for a, b in zip(q, vectors[i])) for i in cand}
    order = sorted(scores, key=lambda i: (-scores[i], i))[:k]
    return {"results": [{"id": doc["ids"][i], "score": scores[i]} for i in order]}
