# 判断: 使用率は int/float（bool を含まない）のみ。0.0〜1.0 の範囲外・NaN・無限大は ValueError。マス数と百分率は四捨五入（.5 は切り上げ）。
import math

# バーの全マス数と記号
# 理由: 表示幅を定数にして、マス数の計算と文字列の組み立てで同じ値を使う
BAR_CELLS = 10
FILLED_MARK = "■"
EMPTY_MARK = "□"


# {"責務": "使用率を 10 マスのバーと百分率の一行にする", "処理": "型と範囲を確認し、マス数と百分率を切り上げ付きの四捨五入で求めて、塗りのマスと空のマスを並べる", "引数": {"ratio": "使用率。0.0 以上 1.0 以下の int または float（bool は不可）"}, "戻り値": "例 「■■■□□□□□□□ 30%」の形の文字列", "エラー": {"TypeError": "ratio が int または float でない（bool を含む）", "ValueError": "ratio が 0.0 から 1.0 の範囲外、または NaN や無限大"}}
def utilization_bar_text(ratio: float) -> str:
    # 型を先に確認する。bool は int の派生なので、数値扱いさせないため明示的に除外する
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は int または float で指定してください")
    # NaN と無限大は範囲判定が成り立たないため、範囲外と同じく ValueError にする
    if not math.isfinite(ratio) or ratio < 0.0 or ratio > 1.0:
        raise ValueError("ratio は 0.0 以上 1.0 以下の有限な値で指定してください")
    # 組み込みの round は偶数丸めになるため、.5 は切り上げる式で丸める
    # マス数と百分率は別々に丸める（0.994 はマスが 10、百分率が 99 になる）
    filled = math.floor(ratio * BAR_CELLS + 0.5)
    percent = math.floor(ratio * 100 + 0.5)
    # 上限の 1.0 では 10 になるが、丸めの誤差で範囲を外れないように念のため挟む
    filled = min(max(filled, 0), BAR_CELLS)
    # 塗りのマスを先に、残りを空のマスで埋めて幅を常に 10 マスに揃える
    bar = FILLED_MARK * filled + EMPTY_MARK * (BAR_CELLS - filled)
    # 百分率は整数にし、バーとの間を一つの空白で区切る
    return f"{bar} {percent}%"
