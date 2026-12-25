# 能力（ability）ごとの採点を、重み付き平均・最高の能力・不足量の報告に使う純粋な関数の集まり（Issue #152）。標準ライブラリだけを使い、モデルの学習や状態には触れない。
# {"責務":{"モジュール":"能力別の採点（{能力名: 0〜1 の float}）を合成し、最高の能力と目標に対する不足を報告する"},
#  "処理":["採点と重みの形式を検査する","能力ごとに重み付き平均を取る（欠けた能力は 0 として扱う）","最高得点の能力を名前順で決める","目標との正の不足だけを集める"],
#  "引数":{},"戻り値":{},
#  "副作用":{"ファイル":"なし","通信":"なし","状態":"なし。引数の dict を書き換えず、新しい dict を返す"},
#  "エラー":"入力の型・範囲・空の入力・不正な重みは ValueError（日本語のメッセージ）"}
import math


# {"責務":{"_is_finite_number":"値が有限の数（int か float、bool を除く）かを判定する"},
#  "処理":["bool を除外する","int または float で、NaN と無限大を除外する"],
#  "引数":{"value":"判定する値"},
#  "戻り値":"有限の数なら True",
#  "副作用":"なし",
#  "エラー":"なし"}
def _is_finite_number(value):
    # bool は int の派生なので、先に除外する
    if isinstance(value, bool):
        return False
    if not isinstance(value, (int, float)):
        return False
    return math.isfinite(value)


# {"責務":{"_check_scores":"採点 dict の形式（キーは文字列、値は [0,1] の有限数）を検査する"},
#  "処理":["dict かを確かめる","キーが空でない文字列かを確かめる","値が [0,1] の有限数かを確かめる"],
#  "引数":{"scores":"検査する採点 dict","名前":"エラー文に出す引数名"},
#  "戻り値":"なし（不正なら例外）",
#  "副作用":"なし",
#  "エラー":"形式が違う場合は ValueError（日本語）"}
def _check_scores(scores, name):
    if not isinstance(scores, dict):
        raise ValueError(f"{name} は dict である必要があります")
    for ability, value in scores.items():
        if not isinstance(ability, str) or ability == "":
            raise ValueError(f"{name} の能力名は空でない文字列である必要があります")
        if not _is_finite_number(value) or not (0 <= value <= 1):
            raise ValueError(f"{name} の {ability} は [0,1] の有限数である必要があります")


# {"責務":{"combine_scores":"複数の採点を、重みの比で能力ごとに加重平均する"},
#  "処理":["parts が空でないかを確かめる","weights の長さと正の有限数であることを確かめる","全 parts の能力名の和集合を作る","能力ごとに各 part の値（欠けは 0）の重み付き平均を取る"],
#  "引数":{"parts":"採点 dict のリスト（各 dict は {能力名: 0〜1 の float}）","weights":"parts と同じ長さの正の有限数のリスト"},
#  "戻り値":"能力名から加重平均値への dict",
#  "副作用":"なし。引数を書き換えない",
#  "エラー":"parts が空、長さ不一致、重みが正の有限数でない、採点の形式が不正な場合は ValueError（日本語）"}
def combine_scores(parts, weights):
    if not isinstance(parts, list) or len(parts) == 0:
        raise ValueError("parts は空でないリストである必要があります")
    if not isinstance(weights, list) or len(weights) != len(parts):
        raise ValueError("weights は parts と同じ長さのリストである必要があります")
    for w in weights:
        if not _is_finite_number(w) or w <= 0:
            raise ValueError("weights は正の有限数である必要があります")
    for part in parts:
        _check_scores(part, "parts の要素")
    # 能力名の和集合。欠けた能力は各 part で 0 として扱う
    abilities = set()
    for part in parts:
        abilities.update(part.keys())
    total_weight = float(sum(weights))
    result = {}
    for ability in sorted(abilities):
        weighted = 0.0
        for part, w in zip(parts, weights):
            weighted += float(w) * float(part.get(ability, 0.0))
        result[ability] = weighted / total_weight
    return result


# {"責務":{"best_ability_head":"採点が最も高い能力の名前を返す"},
#  "処理":["空でないかを確かめる","最高得点を探す","同点は能力名の昇順で先のものを選ぶ"],
#  "引数":{"scores":"能力名から得点への dict"},
#  "戻り値":"最高得点の能力名（同点なら名前順で先のもの）",
#  "副作用":"なし",
#  "エラー":"空の dict や形式が不正な場合は ValueError（日本語）"}
def best_ability_head(scores):
    _check_scores(scores, "scores")
    if len(scores) == 0:
        raise ValueError("scores が空のため、最高の能力を決められません")
    # 得点は降順、同点は名前の昇順で並べ、先頭を選ぶ
    ordered = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    return ordered[0][0]


# {"責務":{"gap_report":"目標に届かない能力だけについて、目標と得点の差（正の不足）を報告する"},
#  "処理":["scores と target の形式を検査する","target の各能力について、scores の値（欠けは 0）を引く","差が正のものだけを残す"],
#  "引数":{"scores":"能力名から得点への dict","target":"能力名から目標値への dict（各値は [0,1] の有限数）"},
#  "戻り値":"能力名から不足量（target - score、正の値のみ）への dict",
#  "副作用":"なし",
#  "エラー":"形式が不正な場合は ValueError（日本語）"}
def gap_report(scores, target):
    _check_scores(scores, "scores")
    _check_scores(target, "target")
    gaps = {}
    for ability in sorted(target.keys()):
        gap = target[ability] - scores.get(ability, 0.0)
        # 目標を満たす（不足が 0 以下）能力は報告しない
        if gap > 0:
            gaps[ability] = gap
    return gaps


# {"責務":{"integrate_ok":"すべての目標を満たしているかを判定する"},
#  "処理":["gap_report で不足を求める","不足が一つも無ければ True を返す"],
#  "引数":{"scores":"能力名から得点への dict","target":"能力名から目標値への dict"},
#  "戻り値":"不足が無ければ True、あれば False",
#  "副作用":"なし",
#  "エラー":"形式が不正な場合は ValueError（日本語）"}
def integrate_ok(scores, target):
    return len(gap_report(scores, target)) == 0
