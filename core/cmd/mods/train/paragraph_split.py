# 長文を段落の境界（空行）で、指定の文字数以内の塊に分ける純粋な関数。
# 文字列の検索と切り出しだけを行い、画面描画や学習本体には関わらない。標準ライブラリだけを使う。
# 段落が文字数を超える時は文の区切り（。！？と改行）で割り、それでも超える文は文字数で切る。

import re

# 段落の境界: 改行の後に空白だけの行が続く所（改行が二つ以上続く所）
_PARAGRAPH_SEP = re.compile(r"\n\s*\n")
# 文の区切りの文字（この文字で終わる所を文の境界にする）
_SENTENCE_END = "。！？\n"


# {"責務":{"_check_args":"本文と文字数の上限の型と値を検査する"},
#  "処理":["text が str かを確かめる","max_chars が bool でない int で、1 以上かを確かめる"],
#  "引数":{"text":"検査する本文","max_chars":"検査する文字数の上限"},
#  "戻り値":"なし（問題があれば例外）",
#  "副作用":"なし",
#  "エラー":"text が str でない、max_chars が 1 以上の int でない場合は ValueError"}
def _check_args(text, max_chars):
    # 本文は文字列でなければ分けられない
    if not isinstance(text, str):
        raise ValueError("text は str で指定してください")
    # bool は int の派生なので別に拒否する
    if isinstance(max_chars, bool) or not isinstance(max_chars, int):
        raise ValueError("max_chars は int で指定してください")
    if max_chars < 1:
        raise ValueError("max_chars は 1 以上で指定してください")


# {"責務":{"_split_sentences":"一つの段落を、文の区切りで終わる文の列に分ける"},
#  "処理":["一文字ずつ見て、文の区切りの文字の直後で文を切る","最後に残った文字があれば末尾の文とする"],
#  "引数":{"paragraph":"分ける段落の文字列"},
#  "戻り値":"文の列（連結すると段落と同じ文字列になる。区切りの文字は直前の文に含める）",
#  "副作用":"なし",
#  "エラー":"なし"}
def _split_sentences(paragraph):
    sentences = []
    current = []
    for ch in paragraph:
        current.append(ch)
        # 区切りの文字で文を閉じる
        if ch in _SENTENCE_END:
            sentences.append("".join(current))
            current = []
    # 区切りで終わらなかった残りも一つの文にする
    if current:
        sentences.append("".join(current))
    return sentences


# {"責務":{"_hard_cut":"文字数の上限を超える一つの文を、上限の文字数ごとに切る"},
#  "処理":["上限の文字数ずつ先頭から切り出す","残りが上限より短ければ最後の部分として返す"],
#  "引数":{"sentence":"切る文字列","max_chars":"一つの塊の文字数の上限（1 以上の int）"},
#  "戻り値":"切り出した文字列の列（最後の一つだけが上限より短いことがある）",
#  "副作用":"なし",
#  "エラー":"なし"}
def _hard_cut(sentence, max_chars):
    pieces = []
    for start in range(0, len(sentence), max_chars):
        pieces.append(sentence[start:start + max_chars])
    return pieces


# {"責務":{"_pack_pieces":"文の列を、上限の文字数以内の塊に順に詰める（上限を超える文は文字数で切る）"},
#  "処理":["文を先頭から見て、今の塊に足しても上限以内なら足す","上限を超える文は今の塊を出してから、文字数で切って出す","最後に残った塊を出す"],
#  "引数":{"sentences":"詰める文の列","max_chars":"一つの塊の文字数の上限（1 以上の int）"},
#  "戻り値":"塊の文字列の列（空白だけの塊は含まない）",
#  "副作用":"なし",
#  "エラー":"なし"}
def _pack_pieces(sentences, max_chars):
    chunks = []
    buf = ""
    for sentence in sentences:
        # 上限を超える文は、今までの塊を出してから文字数で切る
        if len(sentence) > max_chars:
            if buf:
                chunks.append(buf)
                buf = ""
            pieces = _hard_cut(sentence, max_chars)
            # 最後の端切れは次の文と詰められるように残す
            chunks.extend(pieces[:-1])
            buf = pieces[-1]
            continue
        # 今の塊に足しても上限以内なら足す
        if len(buf) + len(sentence) <= max_chars:
            buf += sentence
        else:
            chunks.append(buf)
            buf = sentence
    if buf:
        chunks.append(buf)
    # 空白だけの塊は出さない
    return [chunk for chunk in chunks if chunk.strip()]


# {"責務":{"split_by_paragraph":"長文を段落の境界で、指定の文字数以内の塊の列に分ける"},
#  "処理":["引数を検査する","改行の揃えを行い、空行で段落に分ける","段落を順に、上限以内なら段落ごとに詰め、超えるなら文の区切りで分けて詰める","各塊の前後の空白を取り、空白だけの塊を除く"],
#  "引数":{"text":"分ける本文の文字列","max_chars":"一つの塊の文字数の上限（1 以上の int）"},
#  "戻り値":"塊の文字列の list（各塊は max_chars 以内。空の本文なら空の list）",
#  "副作用":"なし",
#  "エラー":"text が str でない、max_chars が 1 以上の int でない場合は ValueError"}
def split_by_paragraph(text, max_chars):
    _check_args(text, max_chars)
    # 改行の揃えをしてから、空行で段落に分ける
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    paragraphs = [p for p in _PARAGRAPH_SEP.split(normalized) if p.strip()]

    # 段落の列を、段落の境界を保ったまま詰める。段落を超える時だけ文の区切りで分ける
    chunks = []
    buf = ""
    for paragraph in paragraphs:
        # 段落の前後の空白は塊の境界の空白なので取る
        body = paragraph.strip("\n")
        if len(body) <= max_chars:
            # 段落全体が上限以内なら、今の塊に足せるか確かめる（段落の間は空行で区切る）
            joined = body if not buf else buf + "\n\n" + body
            if len(joined) <= max_chars:
                buf = joined
            else:
                chunks.append(buf)
                buf = body
        else:
            # 段落が上限を超えるなら、今の塊を出してから段落の中を文で詰める
            if buf:
                chunks.append(buf)
                buf = ""
            chunks.extend(_pack_pieces(_split_sentences(body), max_chars))
    if buf:
        chunks.append(buf)
    # 各塊の前後の空白を取り、空白だけの塊は出さない
    result = []
    for chunk in chunks:
        stripped = chunk.strip()
        if stripped:
            result.append(stripped)
    return result
