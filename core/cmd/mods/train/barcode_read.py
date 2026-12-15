# バーコードの読み取り（U3310）。画像は読まず、呼び出し側が二値化した一行の 0 と 1 の列（黒が 1）から EAN-13 の 13 桁を読み取る。標準ライブラリだけで動く。
# {"責務":{"module":"一行ぶんの 0/1 の列から EAN-13 の数字を読み取り、読めない時は理由を返す"},
#  "処理":["保護バー（101）の候補を先頭から探す","候補ごとに中央の区切り（01010）と終端の保護バー（101）を確かめる","左の 6 桁を A 表と B 表、右の 6 桁を C 表と照合する","左の並びの偶奇から最初の桁を決め、検査数字を計算して照合する"],
#  "引数":{},"戻り値":{},"副作用":{},
#  "エラー":{"ValueError":"入力が列（list か tuple）でない、要素が 0 と 1 の整数でない（bool を含む）、95 要素に足りない時"},
#  "補足":["読めない時と検査数字が合わない時は例外にせず、ok を false にして理由を返す","候補が複数ある時は、全体が読めた最初の候補を採用する"]}

# EAN-13 の標準の表。A は左側の奇数パリティ、B は左側の偶数パリティ、C は右側の 7 桁の並び（黒が 1）。
_TABLE_A = ("0001101", "0011001", "0010011", "0111101", "0100011",
            "0110001", "0101111", "0111011", "0110111", "0001011")
_TABLE_B = ("0100111", "0110011", "0011011", "0100001", "0011101",
            "0111001", "0000101", "0010001", "0001001", "0010111")
_TABLE_C = ("1110010", "1100110", "1101100", "1000010", "1011100",
            "1001110", "1010000", "1000100", "1001000", "1110100")

# 最初の桁を決める左側 6 桁のパリティの並び（A は奇数、B は偶数）。標準の表に従う。
_FIRST_DIGIT_PARITY = {
    "AAAAAA": 0, "AABABB": 1, "AABBAB": 2, "AABBBA": 3, "ABAABB": 4,
    "ABBAAB": 5, "ABBBAA": 6, "ABABAB": 7, "ABABBA": 8, "ABBABA": 9,
}

# 左側の 7 桁の並びから（数字, パリティ記号）を引く表。A と B は同じ 7 桁の並びを持たない。
_LEFT_LOOKUP = {}
for _d, _p in enumerate(_TABLE_A):
    _LEFT_LOOKUP[_p] = (_d, "A")
for _d, _p in enumerate(_TABLE_B):
    _LEFT_LOOKUP[_p] = (_d, "B")

# 右側の 7 桁の並びから数字を引く表。
_RIGHT_LOOKUP = {p: d for d, p in enumerate(_TABLE_C)}

# 一つのバーコード（保護バー・左 6 桁・中央・右 6 桁・終端）の全体の要素数。
_MODULES = 95


# {"責務":{"_check_input":"読み取りへ渡された列が 0 と 1 の整数だけで、要素数が足りるかを確かめる"},
#  "処理":["list か tuple かを確かめる","要素の型が int で、値が 0 か 1 かを確かめる（bool は拒否）","要素数が 95 以上か確かめる"],
#  "引数":{"bits":"0 と 1 の整数の列"},
#  "戻り値":{"型":"None","値":"なし"},
#  "副作用":{},
#  "エラー":{"ValueError":"列でない、要素が 0 と 1 の int でない、95 要素に足りない時"}}
def _check_input(bits):
    # 文字列や数値は列として扱わない
    if not isinstance(bits, (list, tuple)):
        raise ValueError("bits は list か tuple で指定してください")
    # bool は int の一種なので型を直接比べて除く
    for i, b in enumerate(bits):
        if type(b) is not int or b not in (0, 1):
            raise ValueError("bits は 0 と 1 の整数だけで指定してください: 位置 %d" % i)
    if len(bits) < _MODULES:
        raise ValueError("bits は %d 要素以上で指定してください: %d 要素" % (_MODULES, len(bits)))


# {"責務":{"_check_digit":"先頭 12 桁から EAN-13 の検査数字（13 桁目）を計算する"},
#  "処理":["奇数の位置（0 から数えて偶数）の数字に 1、偶数の位置の数字に 3 を掛けて合計する","合計を 10 で割った余りから 10 を引き、10 の位を外す"],
#  "引数":{"first12":"先頭 12 桁の数字の文字列"},
#  "戻り値":{"型":"int","値":"検査数字（0 から 9）"},
#  "副作用":{},"エラー":{}}
def _check_digit(first12):
    # 位置が偶数（0 から数えて）の数字は 1 倍、奇数は 3 倍にして合計する
    total = sum(int(ch) * (1 if i % 2 == 0 else 3) for i, ch in enumerate(first12))
    return (10 - total % 10) % 10


# {"責務":{"_decode_at":"列の指定の位置から EAN-13 の 95 要素を読み、13 桁の数字を返す"},
#  "処理":["保護バー・中央の区切り・終端の保護バーを確かめる","左の 6 桁を A 表と B 表で照合し、数字と偶奇を決める","右の 6 桁を C 表で照合する","左の偶奇の並びから最初の桁を決める","検査数字を計算して 13 桁目と比べる"],
#  "引数":{"row":"0 と 1 の整数の list（95 要素以上）","start":"保護バーの先頭の位置"},
#  "戻り値":{"型":"tuple","値":"(13 桁の文字列, None)。読めない時は (None, 理由の文字列)"},
#  "副作用":{},"エラー":{},
#  "補足":["検査数字が合わない時も (None, 理由) を返す"]}
def _decode_at(row, start):
    # 95 要素を 0 と 1 の文字列にして、位置で切り出しやすくする
    window = "".join(str(b) for b in row[start:start + _MODULES])
    if window[0:3] != "101":
        return None, "保護バーが違う"
    if window[45:50] != "01010":
        return None, "中央の区切りが違う"
    if window[92:95] != "101":
        return None, "終端の保護バーが違う"

    # 左の 6 桁は A 表か B 表で照合し、どちらの表だったかを並びに残す
    left = []
    parity = []
    for k in range(6):
        seg = window[3 + 7 * k:10 + 7 * k]
        if seg not in _LEFT_LOOKUP:
            return None, "左の %d 桁目が表にない" % (k + 1)
        digit, kind = _LEFT_LOOKUP[seg]
        left.append(str(digit))
        parity.append(kind)

    # 右の 6 桁は C 表で照合する
    right = []
    for k in range(6):
        seg = window[50 + 7 * k:57 + 7 * k]
        if seg not in _RIGHT_LOOKUP:
            return None, "右の %d 桁目が表にない" % (k + 1)
        right.append(str(_RIGHT_LOOKUP[seg]))

    # 左の偶奇の並びから最初の桁を決め、全 12 桁から検査数字を計算して照合する
    first = str(_FIRST_DIGIT_PARITY["".join(parity)])
    digits = first + "".join(left) + "".join(right)
    if _check_digit(digits[:12]) != int(digits[12]):
        return None, "検査数字が合わない"
    return digits, None


# {"責務":{"read_ean13":"0 と 1 の列から EAN-13 の 13 桁を読み取り、読めない時は理由を返す"},
#  "処理":["列の型と要素を確かめる（不正なら ValueError）","保護バーの候補（101）を先頭から集める","候補ごとに _decode_at で読み、最初に読めたものを返す","候補がない、または読めない時は ok を false にして最初の候補の理由を返す"],
#  "引数":{"bits":"0 と 1 の整数の list か tuple（黒が 1、95 要素以上）"},
#  "戻り値":{"型":"dict","値":"成功は {\"ok\": True, \"code\": 13 桁の文字列}、失敗は {\"ok\": False, \"reason\": 理由の文字列}"},
#  "副作用":{},
#  "エラー":{"ValueError":"入力が列でない、要素が 0 と 1 の int でない（bool を含む）、95 要素に足りない時"},
#  "補足":["読めない・検査数字が合わない時は例外にしない","画像の読み込みは行わない"]}
def read_ean13(bits):
    # 入力が不正なら読み取りを始めず ValueError にする
    _check_input(bits)
    row = list(bits)

    # 保護バーの候補は、95 要素が収まる位置だけを先頭から集める
    starts = [i for i in range(len(row) - _MODULES + 1) if row[i:i + 3] == [1, 0, 1]]
    if not starts:
        return {"ok": False, "reason": "保護バーが見つからない"}

    # 候補ごとに読み、最初に読めたものを採用する
    first_reason = None
    for s in starts:
        digits, reason = _decode_at(row, s)
        if digits is not None:
            return {"ok": True, "code": digits}
        if first_reason is None:
            first_reason = reason
    return {"ok": False, "reason": first_reason}
