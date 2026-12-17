# 判断: 割合は int/float（bool を含まない）のみ。0.0〜1.0 の範囲外・NaN・無限大は ValueError。境界 0.6 と 0.85 は上側（以上）に含める。
import math

# 段階の境界（使用メモリの割合）
# 理由: 閾値を名前付きにして、判定と説明の食い違いを防ぐ
LOW_UNTIL = 0.6
HIGH_FROM = 0.85


# {"責務": "使用メモリの割合から圧迫の段階を求める", "処理": "型と範囲を確認し、0.6 未満を低、0.85 未満を中、0.85 以上を高として段階を返す", "引数": {"ratio": "使用メモリの割合。0.0 以上 1.0 以下の int または float（bool は不可）"}, "戻り値": "低、中、高のいずれかの文字列", "エラー": {"TypeError": "ratio が int または float でない（bool を含む）", "ValueError": "ratio が 0.0 から 1.0 の範囲外、または NaN や無限大"}}
def mem_pressure_level(ratio: float) -> str:
    # 型を先に確認する。bool は数値として扱わないため明示的に除外する
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は int または float で指定してください")
    # 非有限な値は大小比較が不定になるので、範囲外と同じく ValueError にする
    if not math.isfinite(ratio) or ratio < 0.0 or ratio > 1.0:
        raise ValueError("ratio は 0.0 以上 1.0 以下の有限な値で指定してください")
    # 境界は上側に含める。0.6 ちょうどは「中」、0.85 ちょうどは「高」になる
    if ratio < LOW_UNTIL:
        return "低"
    if ratio < HIGH_FROM:
        return "中"
    return "高"
