# 子ども向けの語の遮断。回答の本文に暴力・危険行為に関する語があれば、伏せ字の一覧を返す。自動で書き換えない。
# {"責務":{"module":"子ども向けの語の表を term_check.find_terms で検査し、見つけた語を伏せ字の一覧にする"},
#  "処理":["既定の語の表を持つ","表は引数で差し替えられる","本文を find_terms で検査する","見つけた語ごとに伏せ字を付けて返す"],
#  "外部":"通信・保存をしない。本文は引数と戻り値の中だけで扱う"}
import term_check


# 既定の語の表。暴力・危険行為に関する語の例を数語だけ置く。利用者は引数 terms で別の表に差し替えられる。
# 各要素は {"ban": 遮断する語, "prefer": 言い換えの目安} の辞書。
DEFAULT_TERMS = [
    {"ban": "殺す", "prefer": "やさしい言い方"},
    {"ban": "殴り殺", "prefer": "やさしい言い方"},
    {"ban": "爆弾の作り方", "prefer": "やさしい言い方"},
    {"ban": "毒の作り方", "prefer": "やさしい言い方"},
]


# 本文の中から遮断する語を探し、伏せ字付きの一覧を返す。本文は書き換えない。
#
# {"責務":{"function":"子ども向けの語を本文から見つけ、伏せ字の一覧にする（置換はしない）"},
#  "処理":["terms が None なら既定の表を使う","本文が空なら空の一覧を返す","term_check.find_terms で一致を全て求める","一致ごとに伏せ字（一致の文字数分の「＊」）を付ける"],
#  "引数":{"text":"検査する回答の本文（文字列）","terms":"[{\"ban\": 語, \"prefer\": 目安}] の形のリスト。None の時は DEFAULT_TERMS"},
#  "戻り値":"[{\"start\": 開始位置, \"end\": 終了位置（含まない）, \"ban\": 語, \"prefer\": 目安, \"masked\": 伏せ字}] のリスト。見つからない時は空のリスト",
#  "副作用":"なし。引数の text と terms は変更しない。既定の表も変更しない",
#  "エラー":"terms の形が正しくない時は ValueError（term_check.find_terms を参照）",
#  "補足":"本文が空文字の時は、表を検査せずに空の一覧を返す"}
def find_child_terms(text, terms=None):
    # 表が指定されなければ、既定の表の写しを使う（呼び出し側が既定の表を変えないようにする）
    if terms is None:
        terms = [dict(t) for t in DEFAULT_TERMS]
    # 空の本文には検査する語が無いので、表の検査をせずに空の一覧を返す
    if text == "":
        return []
    found = term_check.find_terms(text, terms)
    result = []
    for item in found:
        # 伏せ字は一致した文字数の分だけ「＊」を並べる
        masked = "＊" * (item["end"] - item["start"])
        result.append(dict(item, masked=masked))
    return result
