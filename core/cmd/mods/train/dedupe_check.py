# 学習データの重複（完全一致と近い文）を見つける（U3006）。空白を除いて同じ文を「完全」、三文字組の Jaccard 係数が基準以上の組を「近い」とする。
# {"責務":{"module":"文の列から完全一致と近い重複の組を検出する"},
#  "処理":["入力と基準を検査する","空白を除いた文と三文字組の集合を作る","全ての組を比べ、完全か近いかを記録する"],
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"基準が 0 から 1 の範囲外、または入力が文字列の列でない"}}
KIND_EXACT = "完全"
KIND_NEAR = "近い"
# 近さを測る文字の連続長（三文字組）
GRAM = 3


# {"責務":{"_validate_texts":"入力が文字列の列であることを確かめる"},
#  "引数":{"texts":"検査する入力"},"戻り値":[],"エラー":{"ValueError":"list か tuple でない、または要素が文字列でない"}}
def _validate_texts(texts):
    # 文字列そのものや bytes は「文字の列」であって文の列ではないので拒否する
    if not isinstance(texts, (list, tuple)):
        raise ValueError("texts は文字列の列（list か tuple）にしてください")
    for i, text in enumerate(texts):
        if not isinstance(text, str):
            raise ValueError("texts[" + str(i) + "] が文字列ではありません")


# {"責務":{"_check_threshold":"基準の値が 0 以上 1 以下の数であることを確かめる"},
#  "引数":{"threshold":"近さの基準"},"戻り値":[],"エラー":{"ValueError":"数でない、bool、または範囲外（NaN を含む）"}}
def _check_threshold(threshold):
    # bool は True を 1 として数に見えてしまうので、数として扱わない
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise ValueError("threshold は数にしてください")
    # NaN は比較が偽になるため、範囲の外として拒否する
    if not (0 <= threshold <= 1):
        raise ValueError("threshold は 0 以上 1 以下にしてください")


# {"責務":{"_squash":"文から空白をすべて除いた文字列を作る"},
#  "引数":{"text":"元の文"},"戻り値":{"squashed":"空白を除いた文字列"},"エラー":[]}
def _squash(text):
    # str.split は Unicode の空白をすべて区切りとして扱うので、全角空白や改行も除かれる
    return "".join(text.split())


# {"責務":{"_trigrams":"空白を除いた文字列の三文字組の集合を作る"},
#  "引数":{"squashed":"空白を除いた文字列"},"戻り値":{"grams":"三文字組の集合（短い文は空の集合）"},"エラー":[]}
def _trigrams(squashed):
    # 長さが GRAM 未満の文は三文字組を持たないので、空の集合になる
    return {squashed[i:i + GRAM] for i in range(len(squashed) - GRAM + 1)}


# {"責務":{"_jaccard":"二つの集合の Jaccard 係数を求める"},
#  "引数":{"a":"集合","b":"集合"},"戻り値":{"score":"0 から 1 の係数（両方が空なら 0）"},"エラー":[]}
def _jaccard(a, b):
    union = a | b
    # 両方が空の時は割る数が無いので、似ていないものとして 0 にする
    if not union:
        return 0.0
    return len(a & b) / len(union)


# 学習データの文の列から、完全一致と近い重複の組を見つける（U3006）。
# {"責務":{"find_duplicates":"文の列の全ての組を比べ、重複の組を返す"},
#  "処理":["texts と threshold を検査する","各文を空白除去し、三文字組を作る","i < j の組ごとに完全一致を調べ、無ければ Jaccard を調べる"],
#  "引数":{"texts":"文字列の列","threshold":"近いとみなす Jaccard 係数の下限（0 から 1、既定 0.9）"},
#  "戻り値":[{"first":"前の文の添字","second":"後の文の添字","kind":"完全か近い"}],
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"threshold が範囲外、または texts が文字列の列でない"},
#  "補足":["完全に一致した組は「完全」だけにし、「近い」には重ねない","結果は first、second の昇順","計算は全組を比べるので件数の二乗に比例する"]}
def find_duplicates(texts, threshold=0.9):
    _validate_texts(texts)
    _check_threshold(threshold)
    # 空白を除いた文と三文字組を、組ごとに何度も作り直さないように先に作る
    squashed = [_squash(text) for text in texts]
    grams = [_trigrams(s) for s in squashed]
    found = []
    n = len(texts)
    for i in range(n):
        for j in range(i + 1, n):
            # 完全一致の組は「完全」として記録し、近いの判定はしない
            if squashed[i] == squashed[j]:
                found.append({"first": i, "second": j, "kind": KIND_EXACT})
            elif _jaccard(grams[i], grams[j]) >= threshold:
                found.append({"first": i, "second": j, "kind": KIND_NEAR})
    return found
