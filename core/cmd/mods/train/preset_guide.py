# 用途に応じた既定の設定の案内（U2907）。資源の区分（小・中・大）と用途の文から、presets.py にある項目の名前を一つ提案する。学習はしない。
# {"責務":{"module":"資源の区分と用途の検査、用途の語から系統を選ぶ、presets.py に実在する id だけを返す"},
#  "処理":["_validate_request で区分と用途を検査する","_match_family で用途の語から系統を選ぶ","suggest_preset で区分に合う id を選び、実在を確かめて返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

import presets

# 資源の区分の並び。系統の id の並び（小・中・大）と対応する
RESOURCE_LEVELS = ("小", "中", "大")

# 区分ごとの言い回し（案内の一文に使う）
TIER_WORDS = {"小": "小さい", "中": "中くらいの", "大": "大きい"}

# 資源の区分に合う、用途が無いときの既定（大きさの標準）
SIZE_FALLBACK = {"小": "size-small", "中": "size-medium", "大": "size-large"}

# 用途の語と系統。上から順に、用途の文に含まれる語で最初に合ったものを使う。
# 要素は (語, 系統の名前, (小・中・大のときの presets.py の id))
FAMILIES = (
    ("翻訳", "翻訳", ("translate-fast", "translate", "translate-careful")),
    ("校正", "文章校正", ("proofread-fast", "proofread", "proofread-careful")),
    ("補足", "補足説明", ("annotate-fast", "annotate", "annotate-careful")),
    ("検索", "検索", ("search-fast", "search-standard", "search-careful")),
    ("判断", "文章の判断", ("judgment-fast", "judgment-standard", "judgment-careful")),
    ("コード", "コード", ("code-tiny", "code-edit", "coding-lora")),
    ("ゲーム", "ゲームの案内", ("game-help", "game-help", "game-help")),
    ("計算", "四則演算", ("calc", "calc", "calc")),
    ("名前", "名前の生成", ("name-generator", "name-generator", "name-generator")),
    ("分類", "短い文の分類", ("classify-short", "classify-short", "classify-short")),
    ("やさしい", "やさしい日本語", ("easy-japanese", "easy-japanese", "easy-japanese")),
    ("丁寧", "丁寧語", ("polite-japanese", "polite-japanese", "polite-japanese")),
    ("口調", "口調", ("character", "character", "character")),
    ("会話", "会話の返答", ("chat-tiny", "chat-tiny", "size-large")),
)


# {"責務":{"_validate_request":"資源の区分と用途の文を検査する"},
#  "処理":["区分が 小・中・大 のどれかを確かめる","用途が空でない文字列か確かめる"],
#  "引数":{"resource":"資源の区分","purpose":"用途の文"},"戻り値":"なし（不正なら例外）",
#  "エラー":"区分が 小・中・大 以外、または用途が空や文字列以外なら ValueError"}
def _validate_request(resource, purpose):
    if not isinstance(resource, str) or resource not in RESOURCE_LEVELS:
        raise ValueError("資源の区分は 小・中・大 のどれかにしてください")
    if not isinstance(purpose, str) or purpose.strip() == "":
        raise ValueError("用途は空でない文字列にしてください")


# {"責務":{"_match_family":"用途の文から、最初に合う系統を探す"},
#  "処理":["FAMILIES を上から順に、語が用途の文に含まれるか見る","最初に合ったものを返す"],
#  "引数":{"purpose":"用途の文"},"戻り値":"系統の要素、合う系統が無ければ None",
#  "エラー":"なし（見つからなければ None）"}
def _match_family(purpose):
    for keyword, label, ids in FAMILIES:
        if keyword in purpose:
            return (keyword, label, ids)
    return None


# {"責務":{"suggest_preset":"資源の区分と用途から、presets.py にある項目の名前を一つ選び、一文の理由を添えて返す"},
#  "処理":["区分と用途を検査する","用途の語から系統を選び、区分に合う id が presets.py にあればそれを返す","系統が無い・id が無いときは、区分に合う大きさの既定（size-*）を返す"],
#  "引数":{"resource":"資源の区分（小・中・大）","purpose":"用途の文（空でない文字列）"},
#  "戻り値":{"preset":"presets.py の項目の名前（id）","reason":"選んだ理由の日本語の一文"},
#  "エラー":"区分が 小・中・大 以外、または用途が空や文字列以外なら ValueError",
#  "補足":"合う項目が無いときの既定は、名前が 標準 の項目が presets.py に無いため、区分の大きさに合う size-small・size-medium・size-large を使う"}
def suggest_preset(resource, purpose):
    _validate_request(resource, purpose)
    # presets.py にある id だけを候補にする
    available = {p["id"] for p in presets.PRESETS}

    family = _match_family(purpose)
    if family is not None:
        _, label, ids = family
        chosen = ids[RESOURCE_LEVELS.index(resource)]
        if chosen in available:
            tier = TIER_WORDS[resource]
            reason = f"資源の区分が「{resource}」なので、{label}向けの{tier}項目『{chosen}』を選びました。"
            return {"preset": chosen, "reason": reason}

    # 用途に合う項目が無いときは、資源の区分に合う大きさの既定を返す
    fallback = SIZE_FALLBACK[resource]
    if fallback not in available:
        raise ValueError(f"既定の項目が presets.py にありません: {fallback}")
    reason = f"用途に合う項目がないため、資源の区分が「{resource}」に合う標準の大きさの『{fallback}』を選びました。"
    return {"preset": fallback, "reason": reason}
