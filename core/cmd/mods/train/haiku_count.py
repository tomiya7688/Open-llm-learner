#!/usr/bin/env python3
# 俳句の音数を数え、三句が五七五かを判定する純粋な関数。外部接続はしない。
# {"責務":{"haiku_count":"仮名の三句を入れると、各句の音数と五七五かの判定を返す"},
#  "処理":["仮名の句を一音ずつ数える","拗音（ゃゅょ）と小書きの母音（ぁぃぅぇぉゎ）は直前の音に含め、数えない","促音（っ）と撥音（ん）は一音と数える"],
#  "引数":{"phrases":"三句の仮名の文字列の一覧"},"戻り値":"各句の音数と五七五の判定を持つ辞書",
#  "副作用":{}}

# 直前の音に含めて数えない小書きの仮名（拗音と小書きの母音）
SMALL_KANA = frozenset("ゃゅょぁぃぅぇぉゎ")
# 仮名として認める範囲（ひらがなの基本の範囲）
HIRAGANA_LOW = 0x3041
HIRAGANA_HIGH = 0x3096
# 五七五の各句の音数
TARGET = [5, 7, 5]


def _is_hiragana(ch):
    # {"責務":{"_is_hiragana":"一文字がひらがなかを判定する"},"引数":{"ch":"一文字"},"戻り値":"ひらがなならTrue","副作用":{}}
    return HIRAGANA_LOW <= ord(ch) <= HIRAGANA_HIGH


def _count_morae(phrase):
    # {"責務":{"_count_morae":"一句の音数を数える"},"処理":["各文字を見て、小書きの仮名以外を一音と数える"],"引数":{"phrase":"一句の仮名"},"戻り値":"音数（整数）","副作用":{}}
    # 小書きの仮名は直前の音に含まれるので数えない
    return sum(1 for ch in phrase if ch not in SMALL_KANA)


def check_575(phrases):
    # {"責務":{"check_575":"三句の音数を数え、五七五かを判定する"},"処理":["句が三つあり、各句が空でなく仮名だけかを確かめる","各句の音数を数える","音数が五・七・五に一致するかを判定する"],"引数":{"phrases":"三句の仮名の文字列の一覧"},"戻り値":"{\"音数\": 各句の音数の一覧, \"五七五\": 判定（True または False）}","エラー":"句の数が三でない、句が文字列でない、空、仮名以外の文字があると ValueError","副作用":{}}
    # 句の数を確かめる（推測で補わない）
    if not isinstance(phrases, (list, tuple)) or len(phrases) != 3:
        raise ValueError("句は三つの文字列で与えてください")
    counts = []
    for phrase in phrases:
        # 句が文字列で、空でなく、仮名だけかを確かめる
        if not isinstance(phrase, str) or phrase == "":
            raise ValueError("句は空でない文字列にしてください")
        for ch in phrase:
            if not _is_hiragana(ch):
                raise ValueError("句はひらがなだけで与えてください: " + repr(ch))
        counts.append(_count_morae(phrase))
    # 音数が五七五に一致するかを返す
    return {"音数": counts, "五七五": counts == TARGET}
