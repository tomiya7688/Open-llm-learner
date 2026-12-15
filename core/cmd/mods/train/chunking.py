# 長文の分割（U3201）。文の境界で区間に分け、区間の長さを上限以下にし、次の区間の先頭に前の区間の末尾を重ねる。
# {"責務":{"chunking":"長文を文の境界で区切り、上限以下の区間にし、次の区間の先頭へ前の区間の末尾を重ねる"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"引数の型や範囲が不正な時"}}

# 文の区切りになる文字。句点、感嘆符と疑問符（全角と半角）、全角と半角のピリオド、改行。
SENTENCE_BOUNDARIES = frozenset("。！？!?．.\n")


# 整数の引数を検査する。bool は整数として扱わない。
# {"責務":{"_check_int":"引数が int（bool を除く）で、下限以上であることを確かめる"},
#  "処理":["型が int でない、または bool なら ValueError にする","下限未満なら ValueError にする"],
#  "引数":{"name":"引数名（エラー文に使う）","value":"検査する値","minimum":"許す最小値（int）"},
#  "戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"型が違う時、または最小値未満の時"}}
def _check_int(name, value, minimum):
    # bool は int のサブクラスなので、先に外す
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は int にしてください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上にしてください")


# 文字列を、文の境界で終わる文の列に分ける。境界の文字は直前の文に含める。
# {"責務":{"_split_sentences":"文字列を、境界の文字で終わる文の列に分ける"},
#  "処理":["1文字ずつバッファに入れる","境界の文字が来たらバッファを1文として確定する","最後に残ったバッファを1文として足す"],
#  "引数":{"text":"分ける文字列（str）"},"戻り値":{"sentences":"文の列（list of str）。空文字列なら空の列"},
#  "副作用":{"ファイル":"なし"},"エラー":{"なし":"text は呼び出し元で str と確かめている前提"}}
def _split_sentences(text):
    sentences = []
    buf = []
    for ch in text:
        buf.append(ch)
        if ch in SENTENCE_BOUNDARIES:
            sentences.append("".join(buf))
            buf = []
    # 境界で終わらなかった末尾も1文にする
    if buf:
        sentences.append("".join(buf))
    return sentences


# 今の本体を区間にして chunks へ足し、次の区間の先頭に重ねる文字列を返す。空白だけの本体は区間にしない。
# {"責務":{"_emit_chunk":"本体を区間として記録し、次の区間に重ねる末尾を決める"},
#  "処理":["本体が空白だけなら何もせず、重ねる文字列をそのまま返す","重ねる文字列と本体をつないで区間にする","区間の末尾 overlap 字を、次の区間へ重ねる文字列として返す"],
#  "引数":{"chunks":"区間を足す先の列（list of str）","prefix":"今の区間の先頭に付く重ね文字列（str）","body":"重ねを除いた本体（str）","overlap":"重ねる字数（int, 0 以上）"},
#  "戻り値":{"prefix":"次の区間の先頭に重ねる文字列（str）"},
#  "副作用":{"chunks":"区間を1つ足す（空白だけの本体なら足さない）"},"エラー":[]}
def _emit_chunk(chunks, prefix, body, overlap):
    if not body.strip():
        return prefix
    chunk = prefix + body
    chunks.append(chunk)
    # overlap が 0 のときは重ねない
    if overlap == 0:
        return ""
    return chunk[-overlap:]


# 長文を、文の境界で区切った上限以下の区間の列にする。次の区間の先頭には、前の区間の末尾 overlap 字を重ねる。
# {"責務":{"split_chunks":"長文を上限以下の区間に分け、隣り合う区間を overlap 字ぶん重ねる"},
#  "処理":["text を文の境界で文の列にする","文を本体に足し、本体と重ね分の合計が max_chars 以下に収まるように区間を作る","文が1区間に収まらない時は、max_chars（重ね分を除く）で強制的に切る","空白だけの区間は返さない"],
#  "引数":{"text":"分ける文字列（str）","max_chars":"1区間の最大字数（1 以上の int、bool 不可）","overlap":"次の区間へ重ねる字数（0 以上で max_chars 未満の int、bool 不可）"},
#  "戻り値":{"chunks":"区間の列（list of str）。空文字列なら空の列"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"text が str でない時、max_chars が 1 未満の時、overlap が 0 未満または max_chars 以上の時、型が int でない時"},
#  "補足":["文字数は Python の str の長さ（コードポイント数）で数える","区切り文字は文の末尾に含めて次の文に持ち越さない","各区間の長さは必ず max_chars 以下になる"]}
def split_chunks(text, max_chars, overlap):
    if not isinstance(text, str):
        raise ValueError("text は str にしてください")
    _check_int("max_chars", max_chars, 1)
    _check_int("overlap", overlap, 0)
    if overlap >= max_chars:
        raise ValueError("overlap は max_chars 未満にしてください")

    chunks = []
    # 次の区間の先頭に付く重ね文字列。最初の区間では空
    prefix = ""
    # 今の区間の本体（重ね分を除く）。区間の長さは len(prefix) + len(body) で決まる
    body = ""
    for unit in _split_sentences(text):
        # 本体に入れられる字数は、重ね分の分だけ少なくなる
        limit = max_chars - len(prefix)
        if len(body) + len(unit) <= limit:
            body += unit
            continue
        # 文全体が入らないので、今の本体を区間にしてから続きを考える
        prefix = _emit_chunk(chunks, prefix, body, overlap)
        body = ""
        rest = unit
        # 文が1区間に収まらない時は、上限で強制的に切る
        while len(rest) > max_chars - len(prefix):
            limit = max_chars - len(prefix)
            prefix = _emit_chunk(chunks, prefix, rest[:limit], overlap)
            rest = rest[limit:]
        body = rest
    # 最後に残った本体を区間にする
    _emit_chunk(chunks, prefix, body, overlap)
    return chunks
