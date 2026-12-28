# 評価値の正規化と重み付き集約（Issue #48）。標準ライブラリだけを使う純粋な関数の集まりで、ファイル・通信・学習の状態には触れない。
import math

# 欠損値の扱いとして受け付ける三つの名前。
_MISSING_MODES = ("skip", "zero", "error")


# {"責務":"数（真偽値を除く）が有限かを検査し、float にして返す","処理":["値が int か float で bool でないかを確かめる","float にして有限かを確かめる"],"引数":{"value":"検査する値","name":"エラー文に出す項目の名前"},"戻り値":"有限な float","副作用":"なし","エラー":"数でない・有限でない時は ValueError"}
def _finite(value, name):
    # 真偽値は数として扱わない（True を 1 とみなす誤りを防ぐ）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{name} は有限の数で指定してください")
    return number


# {"責務":"値を下限と上限の間で 0 から 1 に正規化する","処理":["下限と上限が有限で、下限が上限より小さいかを確かめる","値が有限かを確かめる","下限以下は 0、上限以上は 1 に丸める","範囲内は (値-下限)/(上限-下限) で線形に割る"],"引数":{"value":"正規化する評価値","lo":"下限（この値以下は 0）","hi":"上限（この値以上は 1）"},"戻り値":"0 以上 1 以下の float","副作用":"なし","エラー":"数でない・有限でない・下限が上限以上・幅が有限でない時は ValueError"}
def normalize(value, lo, hi):
    lo_f = _finite(lo, "lo")
    hi_f = _finite(hi, "hi")
    if not lo_f < hi_f:
        raise ValueError("下限は上限より小さくしてください")
    # 幅が無限大になる（例: 極端に大きい上限と下限）場合は割り算ができないので拒否する
    width = hi_f - lo_f
    if not math.isfinite(width):
        raise ValueError("正規化する範囲の幅が大きすぎます")
    value_f = _finite(value, "value")
    if value_f <= lo_f:
        return 0.0
    if value_f >= hi_f:
        return 1.0
    return (value_f - lo_f) / width


# {"責務":"評価値を重みつきの平均にまとめ、欠損値の扱いを明示する","処理":["欠損の扱いが skip・zero・error のどれかかを確かめる","scores と weights の形と値（評価値は有限の数か None、重みは 0 以上の有限の数）を検査する","error なら欠損があった時点で拒否する","zero なら None を 0 として全ての名前を使う","skip なら None の名前を除き、残った名前だけで重みを正規化する","使う重みの合計が 0 より大きいことを確かめ、重み付き平均を返す"],"引数":{"scores":"名前から評価値（有限の数）または None（欠損）への辞書","weights":"名前から重み（0 以上の有限の数）への辞書。scores の全ての名前に必要","missing":"欠損の扱い。skip（除いて再正規化）・zero（0 として数える）・error（欠損があれば拒否）"},"戻り値":"score（重み付き平均の float）、used（計算に使った名前の数）、missing（欠損の名前の list）を持つ dict","副作用":"なし","エラー":"引数の形・値の誤り、error 指定での欠損、使う重みの合計が 0 以下の時は ValueError"}
def aggregate(scores, weights, missing="skip"):
    if missing not in _MISSING_MODES:
        raise ValueError("missing は skip・zero・error のどれかにしてください")
    if not isinstance(scores, dict):
        raise ValueError("scores は辞書で指定してください")
    if not isinstance(weights, dict):
        raise ValueError("weights は辞書で指定してください")
    if not scores:
        raise ValueError("評価値が一つもありません")

    names = list(scores.keys())

    # 評価値は None（欠損）か有限の数だけを許す
    values = {}
    for name in names:
        raw = scores[name]
        values[name] = None if raw is None else _finite(raw, f"評価値 {name}")

    # 重みは全ての項目について 0 以上の有限の数であることを確かめる（評価値のない名前も含む）
    weight_of = {}
    for name, raw in weights.items():
        weight = _finite(raw, f"重み {name}")
        if weight < 0:
            raise ValueError(f"重みは 0 以上にしてください: {name}")
        weight_of[name] = weight

    # 評価値のある名前には必ず重みが要る
    for name in names:
        if name not in weight_of:
            raise ValueError(f"重みがありません: {name}")

    missing_names = [name for name in names if values[name] is None]
    if missing == "error" and missing_names:
        raise ValueError("評価値が欠けています: " + ", ".join(missing_names))

    if missing == "zero":
        # 欠損は 0 として、全ての名前を計算に使う
        used_names = names
        pairs = [
            (values[name] if values[name] is not None else 0.0, weight_of[name])
            for name in used_names
        ]
    else:
        # skip（error でここに来るのは欠損がない時だけ）は、欠損のない名前だけで計算する
        used_names = [name for name in names if values[name] is not None]
        pairs = [(values[name], weight_of[name]) for name in used_names]

    total_weight = sum(weight for _, weight in pairs)
    if total_weight <= 0:
        raise ValueError("計算に使う重みの合計が 0 より大きくありません")

    weighted_sum = sum(value * weight for value, weight in pairs)
    return {
        "score": weighted_sum / total_weight,
        "used": len(used_names),
        "missing": missing_names,
    }
