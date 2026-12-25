"""Issue #140 の階層的な動的文字分割（標準ライブラリのみ）。

文字列を文字クラスの境界で区切り、さらに同一クラスの連続を最大 4 文字の塊に分けます。
学習による分割の決定や既存の分かち書きの置き換えは行いません。
"""

# 文字クラスの名称。
_CLASS_HIRAGANA = "hiragana"
_CLASS_KATAKANA = "katakana"
_CLASS_KANJI = "kanji"
_CLASS_DIGIT = "digit"
_CLASS_LATIN = "latin"
_CLASS_SPACE = "space"
_CLASS_OTHER = "other"

# 階層分割で用いる境界の閾値。文字クラスの変化は 1.0 なので、この値で必ず区切られます。
_HIERARCHY_THRESHOLD = 0.5

# 階層分割で 1 つの塊に入れる最大文字数。
_MAX_GROUP_LEN = 4


# {"責務":"境界スコアの閾値で文字列を区切る","処理":["スコア長と閾値を検証する","空文字は空リストを返す","スコアが閾値以上の位置の直後で区切る"],"引数":{"text":"区切る対象の文字列","boundary_scores":"長さ len(text)-1 の境界スコア（浮動小数の列）","threshold":"[0,1] の閾値"},"戻り値":"区切られた文字列のリスト","エラー":"型や長さ、閾値の範囲が不正な時は TypeError または ValueError"}
def split_by_boundaries(text, boundary_scores, threshold):
    # 入力の型を確認する。
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")
    if not isinstance(boundary_scores, list):
        raise TypeError("boundary_scores はリストである必要があります")
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise TypeError("threshold は数値である必要があります")
    if not (0.0 <= float(threshold) <= 1.0):
        raise ValueError("threshold は 0 以上 1 以下である必要があります")

    # 空文字の場合は境界が存在しないため、空リストだけを許す。
    if text == "":
        if boundary_scores:
            raise ValueError("空文字では boundary_scores も空である必要があります")
        return []

    # 境界の数は文字数より 1 少ない。
    if len(boundary_scores) != len(text) - 1:
        raise ValueError("boundary_scores の長さは len(text)-1 である必要があります")

    # 各スコアが有限の数であることを確かめる。
    for score in boundary_scores:
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise TypeError("boundary_scores の要素は数値である必要があります")
        if score != score:  # NaN の判定
            raise ValueError("boundary_scores に NaN は使えません")

    # スコアが閾値以上の位置 i の直後（i+1 の前）で区切る。
    pieces = []
    start = 0
    for i, score in enumerate(boundary_scores):
        if score >= threshold:
            pieces.append(text[start:i + 1])
            start = i + 1
    pieces.append(text[start:])
    return pieces


# {"責務":"1 文字の文字クラスを判定する","処理":["入力が 1 文字の文字列か確認する","Unicode の範囲と ASCII の種類で分類する"],"引数":{"ch":"判定する 1 文字の文字列"},"戻り値":"hiragana・katakana・kanji・digit・latin・space・other のいずれか","エラー":"文字列でない場合や 1 文字でない場合は ValueError"}
def char_class(ch):
    # 1 文字の文字列であることを確認する。
    if not isinstance(ch, str) or len(ch) != 1:
        raise ValueError("char は 1 文字の文字列である必要があります")

    code = ord(ch)
    # ひらがなの範囲（U+3040-U+309F）。
    if 0x3040 <= code <= 0x309F:
        return _CLASS_HIRAGANA
    # カタカナの範囲（U+30A0-U+30FF）。
    if 0x30A0 <= code <= 0x30FF:
        return _CLASS_KATAKANA
    # 漢字の基本範囲（U+4E00-U+9FFF）。
    if 0x4E00 <= code <= 0x9FFF:
        return _CLASS_KANJI
    # 半角の数字 0-9 のみを数字とする。
    if "0" <= ch <= "9":
        return _CLASS_DIGIT
    # ASCII の英字のみをラテン文字とする。
    if ("a" <= ch <= "z") or ("A" <= ch <= "Z"):
        return _CLASS_LATIN
    # 空白類（半角・全角空白、改行、タブなど）。
    if ch.isspace():
        return _CLASS_SPACE
    return _CLASS_OTHER


# {"責務":"隣接する文字のクラスが変わる位置に境界スコアを付ける","処理":["空文字は空リストを返す","隣接する 2 文字の文字クラスを比べる","変化した位置は 1.0、同じ位置は 0.0 とする"],"引数":{"text":"対象の文字列"},"戻り値":"長さ len(text)-1 の浮動小数のリスト","エラー":"text が文字列でない場合は TypeError"}
def class_boundaries(text):
    # 入力が文字列であることを確認する。
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")
    if text == "":
        return []

    # 直前の文字と現在の文字のクラスを比べる。
    scores = []
    prev = char_class(text[0])
    for ch in text[1:]:
        cur = char_class(ch)
        scores.append(1.0 if cur != prev else 0.0)
        prev = cur
    return scores


# {"責務":"文字クラスの境界で分けた後、各塊を最大 4 文字の単一クラスの塊に分ける","処理":["空文字は空リストを返す","class_boundaries の結果を閾値 0.5 で区切る","各区切りを順序を保って最大 4 文字ずつに分ける"],"引数":{"text":"対象の文字列"},"戻り値":"区切り（塊の配列）のリスト。各要素は文字列のリスト","エラー":"text が文字列でない場合は TypeError"}
def hierarchical_split(text):
    # 入力が文字列であることを確認する。
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")
    if text == "":
        return []

    # まず文字クラスの境界で大きく区切る。
    pieces = split_by_boundaries(text, class_boundaries(text), _HIERARCHY_THRESHOLD)

    # 各区切りは単一クラスになっているため、長さだけで最大 4 文字に分ける。
    result = []
    for piece in pieces:
        groups = [piece[i:i + _MAX_GROUP_LEN] for i in range(0, len(piece), _MAX_GROUP_LEN)]
        result.append(groups)
    return result
