#!/usr/bin/env python3
# 三次元図面（ASCII の STL）の要約。三角形の数と座標の範囲（x・y・z の最小・最大）を返す。
# {"責務":{"module":"ASCII の STL 文字列から三角形の数と頂点座標の範囲を数える。バイナリは扱わない"},
#  "処理":["先頭が solid で始まることを確かめる","vertex 行の座標を読み、三角形の数（頂点数 / 3）と範囲を求める"],
#  "補足":"標準ライブラリの re と math だけを使う。facet・endloop などの他の行は見ない。"}
import math
import re

# 頂点の行（vertex x y z）を捕まえる。数の書式は指数表記も含む。
_VERTEX_RE = re.compile(
    r"^\s*vertex\s+(\S+)\s+(\S+)\s+(\S+)\s*$",
    re.MULTILINE | re.IGNORECASE,
)
# ASCII の STL は先頭の語が solid で始まる。
_SOLID_RE = re.compile(r"\A\s*solid(?:\s|\Z)", re.IGNORECASE)


# {"責務":{"summarize_ascii":"ASCII の STL 文字列の三角形の数と座標の範囲を返す"},
#  "引数":{"text":"ASCII の STL の全文（文字列）"},
#  "戻り値":{"triangles":"三角形の数（int）","min":"x・y・z の最小（dict）","max":"x・y・z の最大（dict）"},
#  "副作用":{},
#  "エラー":{"ValueError":"文字列でない・空・先頭が solid で始まらない（バイナリ等）・座標が数でない時"},
#  "補足":"頂点が一つも無い時は triangles を 0 とし、min・max は None を返す。"}
def summarize_ascii(text):
    # 入力の形を確かめ、頂点の座標から件数と範囲を集める
    if not isinstance(text, str):
        raise ValueError("STL は文字列で渡してください")
    if not text.strip():
        raise ValueError("空の入力は要約できません")
    # バイナリ STL（先頭が solid で始まらない）は対象外として拒否する
    if not _SOLID_RE.match(text):
        raise ValueError("ASCII の STL ではありません（先頭が solid ではない）")

    # 頂点の座標を読み、軸ごとの最小・最大を更新する
    axes = ("x", "y", "z")
    lo = None
    hi = None
    vertex_count = 0
    for match in _VERTEX_RE.finditer(text):
        vertex_count += 1
        coords = []
        for token in match.groups():
            try:
                value = float(token)
            except ValueError:
                raise ValueError("頂点の座標が数ではありません: " + token)
            if not math.isfinite(value):
                raise ValueError("頂点の座標が有限の数ではありません: " + token)
            coords.append(value)
        if lo is None:
            lo = list(coords)
            hi = list(coords)
        else:
            for i in range(3):
                if coords[i] < lo[i]:
                    lo[i] = coords[i]
                if coords[i] > hi[i]:
                    hi[i] = coords[i]

    # 三角形は頂点 3 つで一つ。頂点が無ければ範囲は無い
    triangles = vertex_count // 3
    if lo is None:
        return {"triangles": 0, "min": None, "max": None}
    return {
        "triangles": triangles,
        "min": dict(zip(axes, lo)),
        "max": dict(zip(axes, hi)),
    }
