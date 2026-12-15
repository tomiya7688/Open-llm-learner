# 二値画像からの EAN-13 行の切り出し（U3503）。輝度の二次元配列を入力にし、大津の閾値で二値化した行から barcode_read.read_ean13 で読む。
# 画像の読み込みは行わず、標準ライブラリだけで動く。barcode_read.py は変更しない。
import barcode_read


# EAN-13 の一つのバーコードの要素数（保護バー・左 6 桁・中央・右 6 桁・終端）。
_MODULES = 95

# 輝度の範囲と、ヒストグラムの段数。
_LEVELS = 256


# {"責務":"輝度の二次元配列の形と値を検査する（行の列、行は空でなく長さが揃い、値は 0 から 255 の int）",
#  "処理":["list か tuple で、1 行以上あることを確かめる","各行が空でない list か tuple で、長さが揃うことを確かめる","各値が bool でない int で、0 から 255 の範囲にあることを確かめる"],
#  "引数":{"gray":"輝度の二次元配列（行の列、各要素は 0 から 255 の int）"},
#  "戻り値":{"型":"None","値":"なし"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"二次元の列でない、空、行の長さが揃わない、値が 0 から 255 の int でない（bool を含む）場合"}}
def _check_gray(gray):
    if not isinstance(gray, (list, tuple)) or len(gray) == 0:
        raise ValueError("gray は 1 行以上の行の列で指定してください")
    width = None
    for r in gray:
        if not isinstance(r, (list, tuple)) or len(r) == 0:
            raise ValueError("gray の各行は 1 つ以上の値の列で指定してください")
        if width is None:
            width = len(r)
        elif len(r) != width:
            raise ValueError("gray の行の長さが揃っていません")
        for v in r:
            # bool は int の一種だが、輝度としては扱わない
            if type(v) is not int or not 0 <= v < _LEVELS:
                raise ValueError("輝度は 0 から 255 の整数で指定してください: %r" % (v,))


# {"責務":"輝度の二次元配列から大津の閾値を求める（クラス間の分散が最大になる閾値）",
#  "処理":["_check_gray で形と値を検査する","輝度のヒストグラムと全体の合計を作る","閾値 t を 0 から 255 まで動かし、t 以下と t より大きい画素のクラス間分散を計算する","分散が最大の t を、同じ値なら小さい方から選ぶ","どちらかのクラスが空になったら打ち切る"],
#  "引数":{"gray":"輝度の二次元配列（行の列、各要素は 0 から 255 の int）"},
#  "戻り値":{"int":"閾値 t（0 から 255）。輝度が t 以下の画素を黒とみなす"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"gray の形や値が不正な場合（_check_gray と同じ）"},
#  "補足":["全ての画素が同じ輝度なら、その輝度を閾値にする（全画素が黒とみなされる）","引数を書き換えない"]}
def otsu_threshold(gray):
    _check_gray(gray)

    # 輝度ごとの画素数と、全画素の輝度の合計を作る
    hist = [0] * _LEVELS
    total_count = 0
    total_sum = 0
    for r in gray:
        for v in r:
            hist[v] += 1
            total_count += 1
            total_sum += v

    best_t = None
    best_var = -1.0
    only_value = None
    w0 = 0
    sum0 = 0
    for t in range(_LEVELS):
        w0 += hist[t]
        sum0 += t * hist[t]
        if hist[t] > 0 and only_value is None and w0 == total_count:
            only_value = t
        if w0 == 0:
            continue
        w1 = total_count - w0
        if w1 == 0:
            break
        m0 = sum0 / w0
        m1 = (total_sum - sum0) / w1
        # クラス間の分散（閾値の良さ）。大きいほど二つの山がよく分かれる
        var = w0 * w1 * (m0 - m1) ** 2
        if var > best_var:
            best_var = var
            best_t = t

    # 全画素が一つの輝度なら、その輝度を閾値にする
    if best_t is None:
        return only_value if only_value is not None else 0
    return best_t


# {"責務":"一行の輝度を閾値で二値化する（閾値以下を黒の 1、それ以外を白の 0 にする）",
#  "処理":["各画素を閾値と比べる","黒なら 1、白なら 0 の int の列にする"],
#  "引数":{"row":"一行ぶんの輝度の列","t":"閾値"},
#  "戻り値":{"list":"0 と 1 の int の列（黒が 1）"},
#  "副作用":"なし",
#  "エラー":{}}
def _binarize_row(row, t):
    return [1 if v <= t else 0 for v in row]


# {"責務":"一行に EAN-13 の両端のガードと中央の区切りが現れる位置の数を数える（読み取りを試す行の優先度に使う）",
#  "処理":["行の 95 要素の窓を、先頭から 1 つずつずらして調べる","窓の先頭が 101、中央（45 から 49）が 01010、終端（92 から 94）が 101 なら数える"],
#  "引数":{"bits":"0 と 1 の int の列（黒が 1）"},
#  "戻り値":{"int":"ガードの条件を満たす窓の数（0 なら読み取りの候補にならない）"},
#  "副作用":"なし",
#  "エラー":{}}
def _guard_count(bits):
    count = 0
    for s in range(len(bits) - _MODULES + 1):
        if (bits[s:s + 3] == [1, 0, 1]
                and bits[s + 45:s + 50] == [0, 1, 0, 1, 0]
                and bits[s + 92:s + 95] == [1, 0, 1]):
            count += 1
    return count


# {"責務":"二値画像の各行から EAN-13 を探し、読めた最初の行の 0/1 の列と 13 桁を返す（ガードのある行を優先する）",
#  "処理":["_check_gray で入力を検査する","otsu_threshold で閾値を求め、各行を 0/1 の列に二値化する","ガードの条件を満たす行だけを候補にし、ガードの数が多い順（同数は上の行の順）に並べる","候補ごとに barcode_read.read_ean13 で読み、最初に ok になった行を返す","候補がない、または全て読めない時は ok を False にして理由を返す"],
#  "引数":{"gray":"輝度の二次元配列（行の列、各要素は 0 から 255 の int）"},
#  "戻り値":{"dict":"成功は {\"ok\": True, \"row\": 行の番号, \"bits\": 0/1 の列, \"code\": 13 桁の文字列}。失敗は {\"ok\": False, \"reason\": 理由の文字列}"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"gray の形や値が不正な場合（_check_gray と同じ）"},
#  "補足":["読めない行は例外にせず、理由を返す","行が 95 要素に満たない時は候補にならない"]}
def scan_rows(gray):
    _check_gray(gray)
    t = otsu_threshold(gray)
    rows = [_binarize_row(r, t) for r in gray]

    # ガードのある行だけを、ガードの数が多い順に並べる（同数なら上の行を先）
    candidates = []
    for idx, bits in enumerate(rows):
        n = _guard_count(bits)
        if n > 0:
            candidates.append((-n, idx))
    if not candidates:
        return {"ok": False, "reason": "EAN-13 の両端のガードが見つからない"}
    candidates.sort()

    # 候補ごとに読み、最初に読めた行を採用する
    last_reason = None
    for _, idx in candidates:
        res = barcode_read.read_ean13(rows[idx])
        if res["ok"]:
            return {"ok": True, "row": idx, "bits": rows[idx], "code": res["code"]}
        last_reason = res["reason"]
    return {"ok": False, "reason": last_reason}
