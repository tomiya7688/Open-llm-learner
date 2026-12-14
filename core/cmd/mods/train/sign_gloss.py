# 日本語の短文を、対応表の語だけで手話の語順のガロス文字列にする（U2106）。
# {"責務":{"sign_gloss":"対応表の語で日本語の短文を分け、動詞を文末に寄せたガロス文字列と未対応語の一覧を返す（映像は作らない）"},
#  "処理":["文字を先頭から見て、対応表と文法の除外語の中で最も長く一致するものを取る","対応表の語は文節の語として集める","文法の除外語は読み飛ばす","どれにも一致しない連続文字は未対応語として位置と共に記録する","文節ごとに動詞を文末へ移し、語を空白で並べる"],
#  "引数":{},"戻り値":{"型":"なし（モジュール）"},
#  "副作用":{},"エラー":{"TypeError":"to_gloss に文字列以外が渡された場合"},
#  "補足":["対応表は作者が決めた19語（挨拶・基本の動詞・数詞・私）で、20語以内","文法の除外語（は・が・ます など）は対応表に数えず、語順を崩さないための読み飛ばしにだけ使う"]}

# 対応表。キーは日本語の表層形（動詞は語幹）、値はガロス（大文字の語）。
# 件数は20語以内（試験で確認する）。
VOCABULARY = {
    "私": "ME",
    "こんにちは": "HELLO",
    "ありがとう": "THANK-YOU",
    "さようなら": "GOODBYE",
    "行": "GO",
    "来": "COME",
    "食べ": "EAT",
    "見": "SEE",
    "話": "TALK",
    "一": "ONE",
    "二": "TWO",
    "三": "THREE",
    "四": "FOUR",
    "五": "FIVE",
    "六": "SIX",
    "七": "SEVEN",
    "八": "EIGHT",
    "九": "NINE",
    "十": "TEN",
}

# 動詞の語幹。文節の中で文末へ移す対象。
VERBS = frozenset({"行", "来", "食べ", "見", "話"})

# 文法の除外語。語順の判断には使わず、読み飛ばすだけの助詞・語尾。
GRAMMAR_SKIP = frozenset({
    "は", "が", "を", "に", "で", "と", "か", "も",
    "です", "ます", "ました", "ません", "ませんでした",
    "き", "る", "た", "ない", "します", "した", "しません",
})

# 文の区切り（文節を閉じる）になる記号。
SENTENCE_END = frozenset("。！？!?")

# 語の区切りとして読み飛ばす空白と読点。
SEPARATORS = frozenset(" 　\t\n、,")

# 一致判定に使う全ての表層形を、長い順に並べた一覧。
_KEYS = sorted(set(VOCABULARY) | GRAMMAR_SKIP, key=len, reverse=True)


# {"責務":{"to_gloss":"日本語の短文を手話の語順のガロス文字列にし、未対応語を一覧にする"},
#  "処理":["文字列でなければ TypeError にする","先頭から走査し、対応表か除外語に一致する語を取る","未対応の連続文字を位置付きで unknown に積む","文末記号で文節を閉じ、文節ごとに動詞を文末へ移す","文節を ' / ' でつないで gloss にする"],
#  "引数":{"text":"日本語の短文（空文字可）"},
#  "戻り値":{"gloss":"対応表の語を語順に並べた大文字の文字列（全部未対応なら空文字）","unknown":"未対応語の一覧。各要素は {\"word\": 未対応の文字列, \"start\": text 内の開始位置}"},
#  "副作用":{},"エラー":{"TypeError":"text が文字列でない"},
#  "補足":["未対応語は gloss から除き、unknown で報告する"]}
def to_gloss(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で渡してください")

    clauses = []   # 閉じた文節（各文節は {"verb": bool, "gloss": str} の並び）
    current = []   # 書きかけの文節
    unknown = []   # 未対応語の一覧
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        # 文末記号は文節を閉じる
        if ch in SENTENCE_END:
            if current:
                clauses.append(current)
                current = []
            i += 1
            continue
        # 空白・読点は語の区切りとして読み飛ばす
        if ch in SEPARATORS:
            i += 1
            continue
        # 対応表か除外語に一致するものを、最も長い候補から探す
        key = _longest_key_at(text, i)
        if key is not None:
            if key in VOCABULARY:
                current.append({"verb": key in VERBS, "gloss": VOCABULARY[key]})
            # 文法の除外語は読み飛ばすだけ
            i += len(key)
            continue
        # どれにも一致しない連続文字を未対応語として位置と共に記録する
        start = i
        i += 1
        while i < n and not _is_boundary(text, i):
            i += 1
        unknown.append({"word": text[start:i], "start": start})

    if current:
        clauses.append(current)

    # 文節ごとに、名詞・数詞などを先に、動詞を文末に置く
    gloss_clauses = []
    for clause in clauses:
        words = [t["gloss"] for t in clause if not t["verb"]]
        words += [t["gloss"] for t in clause if t["verb"]]
        if words:
            gloss_clauses.append(" ".join(words))

    return {"gloss": " / ".join(gloss_clauses), "unknown": unknown}


# {"責務":{"_longest_key_at":"text の位置 i から始まる、対応表か除外語の最も長い一致を返す"},
#  "処理":["長い順に並んだ表層形を先頭から比べる","一致した最初の表層形を返す"],
#  "引数":{"text":"走査中の文字列","i":"判定を始める位置"},
#  "戻り値":{"key":"一致した表層形。一致が無ければ None"},
#  "副作用":{},"エラー":{},"補足":["_KEYS は長い順なので、先に見つかったものが最長一致になる"]}
def _longest_key_at(text, i):
    for key in _KEYS:
        if text.startswith(key, i):
            return key
    return None


# {"責務":{"_is_boundary":"位置 i で未対応語の連続が止まるかを判定する"},
#  "処理":["空白・読点・文末記号なら止まる","対応表か除外語に一致する位置なら止まる","それ以外は連続を続ける"],
#  "引数":{"text":"判定する文字列","i":"判定する位置"},
#  "戻り値":{"stop":"止まるなら True"},
#  "副作用":{},"エラー":{},"補足":[]}
def _is_boundary(text, i):
    ch = text[i]
    if ch in SENTENCE_END or ch in SEPARATORS:
        return True
    return _longest_key_at(text, i) is not None
