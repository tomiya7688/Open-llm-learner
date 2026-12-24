# 線形の順位付け Recipe（Linear Ranker）。問い（query）と候補の組を、共通の語の特徴で線形に採点する。
# {"責務":{"module":"問いと候補の組に正解（1）か不正解（0）を付けて学習し、候補を得点の高い順に並べる"},
#  "処理":["train: 組の特徴（共通の語を番号に写像した二値の特徴）でロジスティック回帰を SGD で学習する","rank: 問いと候補の特徴から得点を出し、高い順に並べる","evaluate: 問いごとに得点の一番の候補が正解かを数える"],
#  "補足":"重みは固定長の表（4096）で、torch を使わない。特徴は語の一致だけなので、意味の近さは見ない。"}
import json

import artifact_size
import math
import os
import random
import zlib

import bm25
import progress_counts  # 評価の進み具合を作る（ranker_evaluate の progress 用）
import progress_status  # job_id 付きの評価の進み具合を保存する（ranker_evaluate が使う）
import run_stop  # 停止要求の登録と確認（N306）

FORMAT = "open-llm-learner.ranker"  # 成果物の形式名（ranker.json の format）
FORMAT_VERSION = "1"
BUCKETS = 4096
MAX_LINES = 20000
MAX_CANDIDATES = 50
MAX_TEXT_CHARS = 1000


# {"責務":{"_terms":"文字列を小文字にし、単語文字の連なりを語の集合にする"},
#  "引数":{"text":"語に分ける文字列"},"戻り値":"語の集合"}
def _terms(text):
    # BM25 と同じ語の区切り（空白の無い日本語は文字ごと）を使い、検索の結果と揃える
    return set(bm25._terms(text))


# {"責務":{"_features":"問いと候補の組から、共通の語の番号（と一致の割合）の辞書を作る"},
#  "処理":["問いと候補の語の共通部分を求める","共通の語をそれぞれ番号に写像して 1.0 を立てる","問いの語に占める共通の割合を専用の番号に入れる"],
#  "引数":{"query":"問いの文字列","cand":"候補の文字列"},
#  "戻り値":"番号から値への辞書"}
def _features(query, cand):
    q = _terms(query)
    shared = q & _terms(cand)
    feats = {zlib.crc32(t.encode("utf-8")) % BUCKETS: 1.0 for t in shared}
    if q:
        slot = zlib.crc32(b"__ratio__") % BUCKETS
        feats[slot] = feats.get(slot, 0.0) + len(shared) / len(q)
    return feats


# {"責務":{"_score":"重みと特徴から得点（内積と切片の和）を出す"},
#  "引数":{"weights":"番号ごとの重みの一覧","bias":"切片","feats":"特徴の辞書"},"戻り値":"得点"}
def _score(weights, bias, feats):
    return bias + sum(weights[i] * v for i, v in feats.items())


# {"責務":{"_read_pairs":"学習データ（問い TAB 候補 TAB 正解の 0 か 1）を読み、形の誤りを拒否する"},
#  "引数":{"path":"データのパス"},"戻り値":"（問い, 候補, 正解）の一覧",
#  "エラー":"ファイルが無い・列の数・正解の値・上限超えは ValueError"}
def _read_pairs(path):
    if not isinstance(path, str) or not os.path.isfile(path):
        raise ValueError("dataset のファイルが見つかりません")
    pairs = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) != 3:
                raise ValueError(f"{n} 行目は「問い<TAB>候補<TAB>正解」の 3 列にしてください")
            query, cand, label = parts
            if label not in ("0", "1"):
                raise ValueError(f"{n} 行目の正解は 0 か 1 にしてください")
            if not query.strip() or not cand.strip() or len(query) > MAX_TEXT_CHARS or len(cand) > MAX_TEXT_CHARS:
                raise ValueError(f"{n} 行目の問いと候補は空でなく 1000 文字以内にしてください")
            pairs.append((query, cand, int(label)))
            if len(pairs) > MAX_LINES:
                raise ValueError("データは 20000 行以内にしてください")
    if not pairs:
        raise ValueError("学習データが空です")
    return pairs


# {"責務":{"ranker_train":"問いと候補の組から線形の順位付けを学習し、ranker.json を out_dir に書く"},
#  "処理":["データを読み、形を確かめる","epochs と lr と seed の範囲を確かめる","組ごとに SGD でロジスティック損失を下げる","重みと切片を ranker.json に書く"],
#  "引数":{"req":"dataset・out_dir・epochs（既定 5）・lr（既定 0.1）・seed（既定 0）を持つ辞書"},
#  "戻り値":"組の数・out_dir・format",
#  "副作用":{"ファイル":"out_dir に ranker.json を書く"},
#  "エラー":"データや範囲の誤りは ValueError"}
def ranker_train(req):
    pairs = _read_pairs(req.get("dataset"))
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    epochs = req.get("epochs", 5)
    lr = req.get("lr", 0.1)
    seed = req.get("seed", 0)
    if not isinstance(epochs, int) or isinstance(epochs, bool) or not 1 <= epochs <= 50:
        raise ValueError("epochs は 1 から 50 の整数にしてください")
    if not isinstance(lr, (int, float)) or isinstance(lr, bool) or not 0 < lr <= 1:
        raise ValueError("lr は 0 より大きく 1 以下にしてください")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed は整数にしてください")
    feats = [_features(q, c) for q, c, _ in pairs]
    labels = [y for _, _, y in pairs]
    weights = [0.0] * BUCKETS
    bias = 0.0
    rng = random.Random(seed)
    order = list(range(len(pairs)))
    done, stopped = 0, False
    with run_stop.run_registered(out_dir):  # 実行中として登録し、POST /ops/stop を受けられるようにする（N306）
        for _ in range(epochs):
            if run_stop.stop_requested():  # 停止要求は一周（エポック）ごとに見る。今までの重みを保存して正常終了する
                stopped = True
                break
            rng.shuffle(order)
            for i in order:
                p = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, _score(weights, bias, feats[i])))))
                g = (p - labels[i]) * lr
                for k, v in feats[i].items():
                    weights[k] -= g * v
                bias -= g
            done += 1
    os.makedirs(out_dir, exist_ok=True)
    body = {"format": FORMAT, "version": FORMAT_VERSION, "buckets": BUCKETS,
            "bias": bias, "weights": weights}
    with open(os.path.join(out_dir, "ranker.json"), "w", encoding="utf-8") as f:
        json.dump(body, f)
    if stopped:
        run_stop.emit_stopped({"step": done, "steps": epochs, "kind": "ranker"})  # 停止で終わったことを EVENT で知らせる
    return {"pairs": len(pairs), "out_dir": out_dir, "format": FORMAT, "stopped": stopped, "stopped_at_step": done}


# {"責務":{"_load":"ranker.json を読み、形式と番号の数を確かめて返す"},
#  "引数":{"model_dir":"ranker.json のあるフォルダ"},"戻り値":"成果物の辞書",
#  "エラー":"無い・形式や番号の数が違うなら ValueError"}
def _load(model_dir):
    path = os.path.join(model_dir, "ranker.json")
    if not os.path.isfile(path):
        raise ValueError("ranker.json が見つかりません")
    doc = json.loads(artifact_size.read_artifact_text(path))
    if doc.get("format") != FORMAT or doc.get("version") != FORMAT_VERSION:
        raise ValueError("ranker.json の形式または版が違います")
    if doc.get("buckets") != BUCKETS or len(doc.get("weights", [])) != BUCKETS:
        raise ValueError("ranker.json の重みの数が違います")
    return doc


# {"責務":{"ranker_rank":"問いに対する候補を得点の高い順に並べる（同点は元の順）"},
#  "処理":["候補の数と長さを確かめる","候補ごとに得点を出す","得点の高い順に並べ、番号と得点と文字列を返す"],
#  "引数":{"req":"model_dir・query・candidates（文字列の配列）を持つ辞書"},
#  "戻り値":{"ranked":"index・score・text の一覧"},
#  "エラー":"候補の数・形・問いの誤りは ValueError"}
def ranker_rank(req):
    doc = _load(req.get("model_dir", ""))
    query = req.get("query")
    cands = req.get("candidates")
    if not isinstance(query, str) or not query.strip() or len(query) > MAX_TEXT_CHARS:
        raise ValueError("query は空でない文字列で 1000 文字以内にしてください")
    if not isinstance(cands, list) or not (1 <= len(cands) <= MAX_CANDIDATES):
        raise ValueError("candidates は 1 件から 50 件の文字列の配列にしてください")
    if not all(isinstance(c, str) and c and len(c) <= MAX_TEXT_CHARS for c in cands):
        raise ValueError("各候補は空でない文字列で 1000 文字以内にしてください")
    scored = [(_score(doc["weights"], doc["bias"], _features(query, c)), i) for i, c in enumerate(cands)]
    scored.sort(key=lambda x: (-x[0], x[1]))
    return {"ranked": [{"index": i, "score": s, "text": cands[i]} for s, i in scored]}


# {"責務":{"ranker_evaluate":"データの問いごとに、得点の一番の候補が正解かを数え、上位 1 件の正解率を返す"},
#  "処理":["データを読み、問いごとにまとめる","job_id があれば進みの記録を始める","正解の候補を持つ問いだけを数える","得点の一番の候補が正解なら 1 件として数える"],
#  "引数":{"req":"dataset と model_dir を持つ辞書","progress":"省略可。1 問ごとに progress_counts.progress_snapshot の辞書を受け取る関数（省略時は呼ばない）"},
#  "戻り値":{"queries":"評価した問いの数","top1_accuracy":"上位 1 件の正解率"},
#  "エラー":"データや成果物の誤りは ValueError",
#  "副作用":"progress を渡した時だけ、1 問ごとに progress を呼ぶ。req に job_id がある時は progress_status に進みを保存する"}
def ranker_evaluate(req, progress=None):
    doc = _load(req.get("model_dir", ""))
    groups = {}
    for q, c, y in _read_pairs(req.get("dataset")):
        groups.setdefault(q, []).append((c, y))
    total = 0
    hit = 0
    n_groups = len(groups)
    # req に job_id がある時だけ、進み具合を progress_status に保存する（無ければ従来どおり何も書かない）
    status_job = req.get("job_id")
    if progress is None and status_job:
        progress_status.start(status_job, n_groups)
        progress = lambda snap: progress_status.update(status_job, snap["done"])
    for done, (q, items) in enumerate(groups.items(), 1):
        if run_stop.stop_requested():  # 停止要求は一問ごとに見る。そこまでの数で止める（N307）
            run_stop.emit_stopped({"queries": total, "kind": "ranker_eval"})
            return {"queries": total, "top1_accuracy": hit / total if total else None, "stopped": True}
        if any(y for _, y in items):
            total += 1
            best = max(range(len(items)), key=lambda i: (_score(doc["weights"], doc["bias"], _features(q, items[i][0])), -i))
            hit += 1 if items[best][1] == 1 else 0
        # 進み具合は一問ごとに知らせる（正解の候補が無い問いも数える）
        if progress is not None:
            progress(progress_counts.progress_snapshot(done, n_groups))
    if total == 0:
        raise ValueError("正解の候補を持つ問いが 1 件もありません")
    return {"queries": total, "top1_accuracy": hit / total}
