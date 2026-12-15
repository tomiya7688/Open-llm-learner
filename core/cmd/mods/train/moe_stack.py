# MoE の expert の束ね（U3403）。expert ごとの行列（ffn.experts.K.*）を、llama.cpp の MoE の形（先頭の次元が expert 数の一本のテンソル）に並べ替える純粋な関数。
# ファイルや外部には触れず、標準ライブラリだけを使う。GGUF の書き出しは、この結果を既存の仕組みに渡す。
import math


# {"責務":"数の一つを検査し、float にして返す（bool と文字列は拒否し、NaN・無限大も拒否する）",
#  "処理":["bool と int・float 以外を TypeError で拒否する","float に変換し、範囲外の大きさ（OverflowError）も ValueError にする","有限でない値を ValueError で拒否する"],
#  "引数":{"x":"検査する数"},
#  "戻り値":{"float":"検査して変換した数"},
#  "エラー":{"TypeError":"数が int・float 以外、または bool の場合","ValueError":"数が有限でない場合"}}
def _number(x):
    # bool は int の一種だが、数として扱わない
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError("数は int か float で指定してください")
    try:
        v = float(x)
    except OverflowError:
        raise ValueError("数が有限でない（大きすぎる）です")
    if not math.isfinite(v):
        raise ValueError("数は有限な値で指定してください")
    return v


# {"責務":"一つの expert の行列の形を検査する（行の列であること、行が空でないこと、行の長さが揃うこと）",
#  "処理":["list か tuple で、1 行以上あることを確かめる","各行が 1 つ以上の数の列であることを確かめる","行の長さが全て最初の行と同じことを確かめる"],
#  "引数":{"m":"一つの expert の行列","i":"expert の番号（エラー文に使う）"},
#  "戻り値":{"m":"検査を通った行列（そのまま返す）"},
#  "エラー":{"ValueError":"行列でない、行が無い、行が空、行の長さが揃わない場合"}}
def _matrix(m, i):
    if not isinstance(m, (list, tuple)) or len(m) == 0:
        raise ValueError(f"expert {i} は 1 行以上の行の列で指定してください")
    for r in m:
        if not isinstance(r, (list, tuple)) or len(r) == 0:
            raise ValueError(f"expert {i} の各行は 1 つ以上の数の列で指定してください")
    width = len(m[0])
    if any(len(r) != width for r in m):
        raise ValueError(f"expert {i} の行の長さが揃っていません")
    return m


# {"責務":"expert ごとの行列を、expert 順・行優先の一本の数の列と形 [expert 数, 行数, 列数] に束ねる",
#  "処理":["experts が空でない list か tuple であることを確かめる","各 expert の行列の形を検査し、全 expert の形（行数・列数）が揃うことを確かめる","全ての数を検査して float にし、expert 0 の全要素、expert 1 の全要素の順に並べる"],
#  "引数":{"experts":"expert ごとの行列（行の列の列）の list か tuple"},
#  "戻り値":{"dict":"shape（[expert 数, 行数, 列数] の list）と data（float の list、expert 順・行優先）を持つ辞書"},
#  "副作用":"なし（引数を書き換えない）",
#  "エラー":{"ValueError":"experts が list・tuple でない、空、expert の形が揃わない、行が空、行の長さが揃わない、数が有限でない場合","TypeError":"数が int・float 以外（bool を含む）の場合"},
#  "補足":"GGUF の MoE は ffn.experts.K.* を一本に束ねる。この関数はその並べ替えだけを行う"}
def stack_experts(experts):
    if not isinstance(experts, (list, tuple)):
        raise ValueError("experts は list か tuple で指定してください")
    if len(experts) == 0:
        raise ValueError("experts は 1 つ以上必要です")
    # 構造を先に全部検査してから、数を検査する
    mats = [_matrix(m, i) for i, m in enumerate(experts)]
    rows, cols = len(mats[0]), len(mats[0][0])
    for i, m in enumerate(mats):
        if len(m) != rows or len(m[0]) != cols:
            raise ValueError(f"expert {i} の形が expert 0 と揃っていません")
    data = []
    for m in mats:
        for r in m:
            for x in r:
                data.append(_number(x))
    return {"shape": [len(mats), rows, cols], "data": data}
