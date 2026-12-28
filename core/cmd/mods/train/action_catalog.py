# ユーザーの操作（「〇〇する」の選択肢）を固定のデータとして持ち、検索と組み合わせの候補判定を行う純粋な標準ライブラリの部品（Issue #92）。
# ファイルの入出力は行わず、データは CATALOG としてコードに固定する。

# 操作の一覧。各要素は id・category・title・keywords を持つ辞書。
# 同じ category には二つ以上の操作を置く。
CATALOG = [
    {"id": "tr_ja_en", "category": "翻訳", "title": "日本語を英語に翻訳する", "keywords": ["英語", "翻訳", "translate"]},
    {"id": "tr_en_ja", "category": "翻訳", "title": "英語を日本語に翻訳する", "keywords": ["日本語", "翻訳", "translate"]},
    {"id": "proof_typo", "category": "校正", "title": "文章の誤字脱字を直す", "keywords": ["誤字", "脱字", "校正"]},
    {"id": "proof_polite", "category": "校正", "title": "文章の敬語を整える", "keywords": ["敬語", "丁寧", "校正"]},
    {"id": "sum_short", "category": "要約", "title": "長い文章を短く要約する", "keywords": ["要約", "短く", "summary"]},
    {"id": "sum_points", "category": "要約", "title": "文章の要点を箇条書きにする", "keywords": ["要点", "箇条書き", "要約"]},
    {"id": "chat_answer", "category": "チャット", "title": "質問に答える", "keywords": ["質問", "answer", "会話"]},
    {"id": "chat_reply", "category": "チャット", "title": "返事を作る", "keywords": ["返信", "返事", "会話"]},
    {"id": "search_help", "category": "検索", "title": "Helpから答えを探す", "keywords": ["help", "探す", "検索"]},
    {"id": "search_doc", "category": "検索", "title": "資料の中から語を探す", "keywords": ["資料", "検索", "探す"]},
    {"id": "cls_type", "category": "分類", "title": "種類を判定する", "keywords": ["種類", "判定", "分類"]},
    {"id": "cls_emotion", "category": "分類", "title": "文章の感情を分類する", "keywords": ["感情", "分類", "ラベル"]},
]


# {"責務":"カタログが正しい形（辞書の列で、各辞書に id・category・title・keywords があること）かを検査する",
#  "処理":["catalog が list か確かめる","各要素が dict で、必要な項目が文字列（keywords は文字列の list）か確かめる"],
#  "引数":{"catalog":"操作の一覧（辞書の list）"},
#  "戻り値":"なし（検査を通ればそのまま戻る）",
#  "副作用":"なし",
#  "エラー":"形が違う時は ValueError（日本語のメッセージ）"}
def _check_catalog(catalog):
    # 一覧そのものが list でなければ形が違う
    if not isinstance(catalog, list):
        raise ValueError("操作の一覧は list で指定してください")
    # 各要素の項目を順に確かめる
    for item in catalog:
        if not isinstance(item, dict):
            raise ValueError("操作の各要素は辞書で指定してください")
        for key in ("id", "category", "title"):
            if not isinstance(item.get(key), str):
                raise ValueError(f"操作の {key} は文字列で指定してください")
        keywords = item.get("keywords")
        if not isinstance(keywords, list) or not all(isinstance(k, str) for k in keywords):
            raise ValueError("操作の keywords は文字列の list で指定してください")


# {"責務":"文字列の引数が文字列かを検査する",
#  "処理":["値が str か確かめる"],
#  "引数":{"value":"検査する値","name":"引数の名前（メッセージ用）"},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"str でない時は ValueError（日本語のメッセージ）"}
def _check_str(value, name):
    if not isinstance(value, str):
        raise ValueError(f"{name} は文字列で指定してください")


# {"責務":"キーワード検索を行い、title か keywords に text を含む操作の id を一覧の順に返す",
#  "処理":["catalog の形を検査する","text が文字列で空でないか確かめる","text を小文字にし、title と keywords の小文字と部分一致するものを一覧の順に集める"],
#  "引数":{"catalog":"操作の一覧","text":"検索する語（大文字小文字は区別しない）"},
#  "戻り値":"一致した操作の id の list（一覧の順。一致が無ければ空の list）",
#  "副作用":"なし",
#  "エラー":"catalog が不正、text が文字列でない、または空の時は ValueError（日本語）"}
def search(catalog, text):
    _check_catalog(catalog)
    _check_str(text, "検索語")
    # 前後の空白を除いた語で検索する
    needle = text.strip().lower()
    if needle == "":
        raise ValueError("検索語を入力してください")
    found = []
    for item in catalog:
        # title と各 keyword のどれかに含まれれば一致とする
        haystacks = [item["title"].lower()] + [k.lower() for k in item["keywords"]]
        if any(needle in h for h in haystacks):
            found.append(item["id"])
    return found


# {"責務":"操作を category ごとに分け、category の出現順に id の list を持つ辞書を作る",
#  "処理":["catalog の形を検査する","category の初出順に辞書の項目を作る","各操作の id をその category の list に入れる"],
#  "引数":{"catalog":"操作の一覧"},
#  "戻り値":"category をキー、id の list を値とする辞書",
#  "副作用":"なし",
#  "エラー":"catalog が不正な時は ValueError（日本語）"}
def by_category(catalog):
    _check_catalog(catalog)
    grouped = {}
    for item in catalog:
        # 初めて出た category は空の list を作る
        grouped.setdefault(item["category"], []).append(item["id"])
    return grouped


# {"責務":"二つの操作を組み合わせられるかを判定し、理由を日本語で返す",
#  "処理":["引数の型を検査する","catalog の形を検査する","二つの id が一覧にあるか確かめる","両方あり category が異なる時だけ ok にする"],
#  "引数":{"first_id":"一つ目の操作の id","second_id":"二つ目の操作の id","catalog":"操作の一覧"},
#  "戻り値":"{\"ok\": 真偽値, \"reason\": 日本語の理由}",
#  "副作用":"なし",
#  "エラー":"引数や catalog の型が違う時は ValueError（日本語）。存在しない id は ok が False の結果になる"}
def combine(first_id, second_id, catalog):
    _check_str(first_id, "一つ目の操作の id")
    _check_str(second_id, "二つ目の操作の id")
    _check_catalog(catalog)
    # id で操作を引けるように辞書を作る
    index = {item["id"]: item for item in catalog}
    if first_id not in index:
        return {"ok": False, "reason": f"一つ目の操作が見つかりません: {first_id}"}
    if second_id not in index:
        return {"ok": False, "reason": f"二つ目の操作が見つかりません: {second_id}"}
    first = index[first_id]
    second = index[second_id]
    # 同じ category の組み合わせは組み合わせの候補にしない
    if first["category"] == second["category"]:
        return {"ok": False, "reason": "同じ分類の操作は組み合わせられません"}
    return {"ok": True, "reason": "異なる分類の操作なので組み合わせられます"}
