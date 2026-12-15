# 額の外寸と材料の長さ（U3611）。作品の寸法・マット幅・見付けの幅から額の外寸を求め、四辺の材料を材料の長さに割り付けて本数と切り損失を出す純粋な関数。
# 式: 外寸 = 作品 + 2 × マット幅 + 2 × 見付けの幅（幅と高さのそれぞれ）。四辺は 45 度の留めで切り、各辺の材料の長さは外寸の辺と同じとする。
# 割り付け: 材料を長い順に並べ、先に入る材料（最初に空きのある材料）へ詰める。2 本目以降は切断の刃の幅（kerf_mm）を前の材料との間に足す。切り損失 = 刃の幅 × 切断の回数（切断の回数 = 材料の数 − 本数）。設計に刃の幅の値が無いため、既定は 0 とする。
# ファイルや外部には触れず、標準ライブラリだけを使う。
import math


# 割り付けで、材料の長さの合計が材料の長さを超えないための許容誤差（mm）
_EPS = 1e-9


# {"責務":"寸法の一つを検査し、float にして返す（bool と文字列は拒否し、NaN・無限大も拒否する）",
#  "処理":["bool と int・float 以外を TypeError で拒否する","float に変換し、範囲外の大きさ（OverflowError）も ValueError にする","有限でない値を ValueError で拒否する"],
#  "引数":{"x":"検査する数","name":"エラー文に使う寸法の名前"},
#  "戻り値":{"float":"検査して変換した数"},
#  "エラー":{"TypeError":"数が int・float 以外、または bool の場合","ValueError":"数が有限でない場合"}}
def _number(x, name):
    # bool は int の一種だが、寸法として扱わない
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"{name} は int か float で指定してください")
    try:
        v = float(x)
    except OverflowError:
        raise ValueError(f"{name} が有限でない（大きすぎる）です")
    if not math.isfinite(v):
        raise ValueError(f"{name} は有限な値で指定してください")
    return v


# {"責務":"正の寸法を検査する（0 以下は拒否する）",
#  "処理":["_number で数として検査する","0 以下なら ValueError で拒否する"],
#  "引数":{"x":"検査する寸法（mm）","name":"エラー文に使う寸法の名前"},
#  "戻り値":{"float":"検査した寸法"},
#  "エラー":{"TypeError":"数でない場合","ValueError":"0 以下、または有限でない場合"}}
def _positive(x, name):
    v = _number(x, name)
    if v <= 0:
        raise ValueError(f"{name} は 0 より大きい値で指定してください")
    return v


# {"責務":"切り損失の刃の幅を検査する（0 以上であることを確かめる）",
#  "処理":["_number で数として検査する","負の値なら ValueError で拒否する"],
#  "引数":{"x":"刃の幅（mm）"},
#  "戻り値":{"float":"検査した刃の幅"},
#  "エラー":{"TypeError":"数でない場合","ValueError":"負の値、または有限でない場合"}}
def _kerf(x):
    v = _number(x, "刃の幅")
    if v < 0:
        raise ValueError("刃の幅は 0 以上の値で指定してください")
    return v


# {"責務":"額の外寸と材料の割り付けを求める（作品の寸法から外寸を出し、四辺の材料を材料の長さに詰めて本数と切り損失を数える）",
#  "処理":["作品の幅・高さ、マット幅、見付けの幅、材料の長さを正の数として検査する","刃の幅を 0 以上として検査する","外寸を式どおりに求める","四辺の材料（幅の辺 2 本・高さの辺 2 本）を長い順に並べる","どの材料も材料の長さ以下であることを確かめる","先頭から最初に入る材料へ詰め、入らなければ新しい材料を足す","切断の回数と切り損失（刃の幅 × 切断の回数）を求める"],
#  "引数":{"work_w_mm":"作品の幅（mm）","work_h_mm":"作品の高さ（mm）","mat_mm":"マットの幅（mm、各辺）","face_mm":"見付けの幅（mm、各辺）","bar_mm":"材料の長さ（mm）","kerf_mm":"切断の刃の幅（mm、既定 0）"},
#  "戻り値":{"dict":{"outer_w_mm":"外寸の幅（mm）","outer_h_mm":"外寸の高さ（mm）","pieces_mm":"四辺の材料の長さ（長い順）","bars":"必要な材料の本数","cuts":"切断の回数","kerf_loss_mm":"切り損失の合計（mm）","bar_layout":"材料ごとの材料の長さの列（割り付けの結果）"}},
#  "エラー":{"TypeError":"寸法が数でない場合","ValueError":"寸法が 0 以下、刃の幅が負、有限でない、または材料の長さより長い辺がある場合"}}
def frame_size(work_w_mm, work_h_mm, mat_mm, face_mm, bar_mm, kerf_mm=0.0):
    ww = _positive(work_w_mm, "作品の幅")
    wh = _positive(work_h_mm, "作品の高さ")
    mat = _positive(mat_mm, "マットの幅")
    face = _positive(face_mm, "見付けの幅")
    bar = _positive(bar_mm, "材料の長さ")
    kerf = _kerf(kerf_mm)

    # 外寸 = 作品 + 2 × マット幅 + 2 × 見付けの幅
    outer_w = ww + 2 * mat + 2 * face
    outer_h = wh + 2 * mat + 2 * face

    # 四辺の材料（幅の辺 2 本・高さの辺 2 本）を長い順に並べる
    pieces = sorted([outer_w, outer_w, outer_h, outer_h], reverse=True)
    for p in pieces:
        if p > bar + _EPS:
            raise ValueError("外寸の辺が材料の長さより長いため、割り付けできません")

    layout = _pack(pieces, bar, kerf)

    # 切断の回数は、材料の数から本数を引いた数（1 本に k 個入れば k − 1 回切る）
    cuts = len(pieces) - len(layout)
    kerf_loss = kerf * cuts

    return {
        "outer_w_mm": outer_w,
        "outer_h_mm": outer_h,
        "pieces_mm": pieces,
        "bars": len(layout),
        "cuts": cuts,
        "kerf_loss_mm": kerf_loss,
        "bar_layout": layout,
    }


# {"責務":"長い順の材料を、先頭から最初に入る材料へ詰める（first-fit decreasing）",
#  "処理":["材料ごとの使った長さと長さの列を持つ","各材料を、入る最初の材料へ入れる（既に入っている材料には刃の幅を足す）","入る材料が無ければ新しい材料を足す"],
#  "引数":{"pieces":"長い順の材料の長さの列（mm）","bar":"材料の長さ（mm）","kerf":"刃の幅（mm）"},
#  "戻り値":{"list":"材料ごとの長さの列"},
#  "エラー":{}}
def _pack(pieces, bar, kerf):
    # 各要素は [使った長さ, 入った材料の長さの列]
    bars = []
    for p in pieces:
        placed = False
        for b in bars:
            # 材料に既に入っている時だけ、刃の幅を前の材料との間に足す
            need = kerf + p if b[1] else p
            if b[0] + need <= bar + _EPS:
                b[0] += need
                b[1].append(p)
                placed = True
                break
        if not placed:
            bars.append([p, [p]])
    return [b[1] for b in bars]
