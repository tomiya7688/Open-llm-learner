# エージェントの道具選択（U665）。道具の説明文と質問文を文字 n-gram の埋め込みにし、類似度が最も高い道具を選ぶ。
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
