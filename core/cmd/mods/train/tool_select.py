# エージェントの道具選択（U665）。道具の説明文と質問文を文字 n-gram の埋め込みにし、類似度が最も高い道具を選ぶ。
import numpy as np

import embed_search

DEFAULT_MIN_SCORE = 0.05
MAX_QUESTION_CHARS = 2000


# {"責務":{"_check_tools":"道具の一覧の形を検査する"},
#  "引数":{"tools":"{name, description} の辞書のリスト"},"戻り値":"なし",
#  "エラー":"list でない・要素が辞書でない・name が空や重複や非文字列・description が文字列でないなら ValueError"}
def _check_tools(tools):
    if not isinstance(tools, list):
        raise ValueError("tools は道具の一覧（list）にしてください")
    seen = set()
    for tool in tools:
        if not isinstance(tool, dict):
            raise ValueError("道具は name と description を持つ辞書にしてください")
        name = tool.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("道具の name は空でない文字列にしてください")
        if name in seen:
            raise ValueError("道具の name が重複しています: %s" % name)
        seen.add(name)
        if not isinstance(tool.get("description"), str):
            raise ValueError("道具の description は文字列にしてください")


# {"責務":{"select_tool":"質問文に最も合う道具を、説明文との埋め込みの類似度で選ぶ"},
#  "処理":["入力を検査する","道具の説明文と質問文を embed_text で埋め込む","内積（L2 正規化済みなのでコサイン類似度）が最大の道具を選ぶ","下限未満なら選ばない"],
#  "引数":{"question":"質問文","tools":"{name, description} の一覧","k":"返す候補数（既定 1。1 の時は最良の一件の辞書、2 以上は上位の辞書のリスト）","min_score":"選ぶ下限（既定 0.05）"},
#  "戻り値":"{name, score}（k が 2 以上なら下限以上の上位 k 件のリスト）。道具が空・下限未満なら None（k が 2 以上でも None）",
#  "エラー":"tools が list でない・name が空や重複・description が文字列でない・question が空や文字列でない・k が 1 以上の整数でないなら ValueError"}
def select_tool(question, tools, k=1, min_score=DEFAULT_MIN_SCORE):
    if not isinstance(question, str) or not question.strip():
        raise ValueError("question は空でない文字列にしてください")
    if len(question) > MAX_QUESTION_CHARS:
        raise ValueError("question は %d 文字以内にしてください" % MAX_QUESTION_CHARS)
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k は 1 以上の整数にしてください")
    _check_tools(tools)
    if not tools:
        return None
    qvec = embed_search.embed_text(question)
    scored = []
    for tool in tools:
        # 名前も説明に足して埋め込む（説明が空でも名前で選べるように）
        tvec = embed_search.embed_text(tool["name"] + " " + tool["description"])
        scored.append({"name": tool["name"], "score": sum(a * b for a, b in zip(qvec, tvec))})
    # 同点は先に宣言された道具を優先する（sorted は安定）
    scored.sort(key=lambda r: -r["score"])
    kept = [r for r in scored if r["score"] >= min_score][:k]
    if not kept:
        return None
    return kept[0] if k == 1 else kept


RANKER_VERSION = 1
RANKER_DIM = embed_search.DEFAULT_DIM
RANKER_SEED = 0


# {"責務":{"_features":"質問と道具ごとの特徴行列（要素ごとの積 dim 列＋内積 1 列）を作る"},
#  "引数":{"question":"質問文","tools":"検査済みの道具の一覧"},
#  "戻り値":"形が (道具数, dim+1) の numpy 配列"}
def _features(question, tools):
    qvec = np.array(embed_search.embed_text(question), dtype=np.float64)
    rows = []
    for tool in tools:
        # select_tool と同じく名前も説明に足して埋め込む
        tvec = np.array(embed_search.embed_text(tool["name"] + " " + tool["description"]), dtype=np.float64)
        prod = qvec * tvec
        rows.append(np.concatenate([prod, [prod.sum()]]))
    return np.array(rows)


# {"責務":{"_check_model":"ranker の重みの版と形状を検査し、重みと偏りを返す"},
#  "引数":{"model":"{version, dim, weights, bias} の辞書"},
#  "戻り値":"(重みの numpy 配列, 偏りの float)",
#  "エラー":"辞書でない・版や dim が違う・重みの形が (dim+1,) でない・数値でない・非有限なら ValueError"}
def _check_model(model):
    if not isinstance(model, dict):
        raise ValueError("model は辞書にしてください")
    if model.get("version") != RANKER_VERSION:
        raise ValueError("model の version が一致しません")
    if model.get("dim") != RANKER_DIM:
        raise ValueError("model の dim が一致しません")
    try:
        weights = np.array(model.get("weights"), dtype=np.float64)
        bias = float(model.get("bias"))
    except (TypeError, ValueError):
        raise ValueError("model の weights と bias は数値にしてください")
    if weights.shape != (RANKER_DIM + 1,):
        raise ValueError("model の weights の形が不正です")
    if not np.all(np.isfinite(weights)) or not np.isfinite(bias):
        raise ValueError("model に有限でない値があります")
    return weights, bias


# {"責務":{"rerank_tools":"学習済みの線形 ranker で道具を再順位付けする（select_tool は変えない）"},
#  "処理":["入力と model を検査する","道具ごとの特徴に重みを掛けて score を出す","score の降順（同点は宣言順）に並べる"],
#  "引数":{"question":"質問文","candidates":"{name, description} の一覧（select_tool と同じ）","model":"train_ranker の戻り値"},
#  "戻り値":"{name, score} の降順リスト",
#  "エラー":"question が空や文字列でない・candidates が空や不正・model の版や形状が不一致なら ValueError"}
def rerank_tools(question, candidates, model):
    if not isinstance(question, str) or not question.strip():
        raise ValueError("question は空でない文字列にしてください")
    if len(question) > MAX_QUESTION_CHARS:
        raise ValueError("question は %d 文字以内にしてください" % MAX_QUESTION_CHARS)
    _check_tools(candidates)
    if not candidates:
        raise ValueError("candidates は空にできません")
    weights, bias = _check_model(model)
    scores = _features(question, candidates) @ weights + bias
    scored = [{"name": t["name"], "score": float(s)} for t, s in zip(candidates, scores)]
    # sorted は安定なので同点は宣言順
    scored.sort(key=lambda r: -r["score"])
    return scored


# {"責務":{"train_ranker":"正解の道具を他より高くする線形の対数損失（softmax）を勾配降下で学習する"},
#  "処理":["入力を検査する","各例で全道具の特徴を作る","重みをゼロ初期化し固定の学習率で勾配降下する（種固定で決定的）"],
#  "引数":{"examples":"{question, tool_name} の列","tools":"{name, description} の一覧（正解と負例の元。examples だけでは説明文が無いため必須）","epochs":"反復回数（既定 300）","lr":"学習率（既定 20。特徴が小さいため大きめ）"},
#  "戻り値":"{version, dim, weights, bias} の辞書",
#  "エラー":"examples が空・形が不正・tool_name が tools に無い・epochs や lr が不正なら ValueError"}
def train_ranker(examples, tools, epochs=300, lr=20.0):
    _check_tools(tools)
    if not tools:
        raise ValueError("tools は空にできません")
    if not isinstance(examples, list) or not examples:
        raise ValueError("examples は空でない list にしてください")
    if isinstance(epochs, bool) or not isinstance(epochs, int) or epochs < 1:
        raise ValueError("epochs は 1 以上の整数にしてください")
    if isinstance(lr, bool) or not isinstance(lr, (int, float)) or not lr > 0:
        raise ValueError("lr は正の数にしてください")
    names = [t["name"] for t in tools]
    data = []
    for ex in examples:
        if not isinstance(ex, dict):
            raise ValueError("example は辞書にしてください")
        q, name = ex.get("question"), ex.get("tool_name")
        if not isinstance(q, str) or not q.strip() or len(q) > MAX_QUESTION_CHARS:
            raise ValueError("example の question が不正です")
        if name not in names:
            raise ValueError("未知の道具名です: %s" % (name,))
        data.append((_features(q, tools), names.index(name)))
    # 乱数の種を固定（初期値の微小なゆらぎと順序の決定性のため）
    rng = np.random.RandomState(RANKER_SEED)
    weights = rng.normal(0.0, 1e-3, RANKER_DIM + 1)
    bias = 0.0
    for _ in range(epochs):
        gw = np.zeros_like(weights)
        gb = 0.0
        for feats, target in data:
            logits = feats @ weights + bias
            logits -= logits.max()
            probs = np.exp(logits)
            probs /= probs.sum()
            # softmax 対数損失の勾配: 特徴の期待値との差
            gw += feats.T @ probs - feats[target]
        weights -= lr * gw / len(data)
        bias -= lr * gb / len(data)
    return {"version": RANKER_VERSION, "dim": RANKER_DIM, "weights": weights.tolist(), "bias": float(bias)}
