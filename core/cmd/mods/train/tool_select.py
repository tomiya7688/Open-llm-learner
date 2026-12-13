# エージェントの道具選択（U665）。道具の説明文と質問文を文字 n-gram の埋め込みにし、類似度が最も高い道具を選ぶ。
import re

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


# {"責務":{"_select_tool_core":"質問文に最も合う道具を、説明文との埋め込みの類似度で選ぶ（select_tool の本体）"},
#  "処理":["入力を検査する","道具の説明文と質問文を embed_text で埋め込む","内積（L2 正規化済みなのでコサイン類似度）が最大の道具を選ぶ","下限未満なら選ばない"],
#  "引数":{"question":"質問文","tools":"{name, description} の一覧","k":"返す候補数（既定 1。1 の時は最良の一件の辞書、2 以上は上位の辞書のリスト）","min_score":"選ぶ下限（既定 0.05）"},
#  "戻り値":"{name, score}（k が 2 以上なら下限以上の上位 k 件のリスト）。道具が空・下限未満なら None（k が 2 以上でも None）",
#  "エラー":"tools が list でない・name が空や重複・description が文字列でない・question が空や文字列でない・k が 1 以上の整数でないなら ValueError"}
def _select_tool_core(question, tools, k, min_score):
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


QUOTE_PATTERN = re.compile(r"「([^」]*)」|\"([^\"]*)\"")
INT_PATTERN = re.compile(r"-?\d+")


# {"責務":{"generate_args":"道具の宣言（params）に合わせ、質問文から引数の値を取り出す"},
#  "処理":["params の形を検査する","文字列（string）は質問文の引用（「」や \"\"）の中身を順に、無ければ既定値を使う","整数（integer）は質問文の数字を順に使い、無ければ既定値を使う","必須で値が取れなければ拒否する"],
#  "引数":{"question":"質問文","tool":"{name, description, params} の辞書。params は {name, type(string/integer), default(任意), required(既定 True)} のリスト"},
#  "戻り値":"引数名から値への辞書。params が無ければ空の辞書",
#  "エラー":"params の形が不正・型が未対応・必須引数の値が取れない・既定値の型が不一致なら ValueError"}
def generate_args(question, tool):
    params = tool.get("params", [])
    if not isinstance(params, list):
        raise ValueError("params は list にしてください")
    quotes = [a or b for a, b in QUOTE_PATTERN.findall(question)]
    # 引用の中身が空のものは値として使わない
    quotes = [q for q in quotes if q.strip()]
    numbers = [int(n) for n in INT_PATTERN.findall(question)]
    args = {}
    seen = set()
    for p in params:
        if not isinstance(p, dict) or not isinstance(p.get("name"), str) or not p["name"]:
            raise ValueError("params の要素は name を持つ辞書にしてください")
        name = p["name"]
        if name in seen:
            raise ValueError("引数名が重複しています: %s" % name)
        seen.add(name)
        ptype = p.get("type")
        if ptype not in ("string", "integer"):
            raise ValueError("引数 %s の type は string か integer にしてください" % name)
        pool = quotes if ptype == "string" else numbers
        if pool:
            args[name] = pool.pop(0)
        elif "default" in p:
            default = p["default"]
            ok = isinstance(default, str) if ptype == "string" else (isinstance(default, int) and not isinstance(default, bool))
            if not ok:
                raise ValueError("引数 %s の default の型が type と一致しません" % name)
            args[name] = default
        elif p.get("required", True):
            raise ValueError("必須の引数 %s を質問文から取れません" % name)
    return args


# {"責務":{"select_tool":"質問文に最も合う道具を選び、auto_run=True の時だけ引数を作って実行する"},
#  "処理":["_select_tool_core で道具を選ぶ","auto_run が False ならそのまま返す","True なら registry から関数を引き、generate_args で引数を作って呼ぶ"],
#  "引数":{"question":"質問文","tools":"{name, description, params(任意)} の一覧","k":"返す候補数（既定 1）","min_score":"選ぶ下限（既定 0.05）","auto_run":"True の時だけ選んだ道具を実行する（既定 False）","registry":"道具名から関数への辞書（auto_run=True の時に必要。関数は引数を名前付きで受ける）"},
#  "戻り値":"auto_run=False は従来どおり {name, score}（k が 2 以上ならリスト）か None。auto_run=True は {tool, args, result}（選ばれなければ None。k は 1 のみ）",
#  "副作用":"auto_run=True の時だけ道具の関数が呼ばれる",
#  "エラー":"従来の入力不正に加え、auto_run=True で registry が辞書でない・道具名が未登録・k が 1 以外・必須引数が取れないなら ValueError"}
def select_tool(question, tools, k=1, min_score=DEFAULT_MIN_SCORE, auto_run=False, registry=None):
    if not auto_run:
        return _select_tool_core(question, tools, k, min_score)
    if k != 1:
        raise ValueError("auto_run=True では k は 1 にしてください")
    chosen = _select_tool_core(question, tools, 1, min_score)
    if chosen is None:
        return None
    if not isinstance(registry, dict) or not callable(registry.get(chosen["name"])):
        raise ValueError("道具が未登録です: %s" % chosen["name"])
    tool = next(t for t in tools if t["name"] == chosen["name"])
    args = generate_args(question, tool)
    return {"tool": chosen["name"], "args": args, "result": registry[chosen["name"]](**args)}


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
