"""推論結果の検証レポートを作る純粋関数を提供するモジュール。

入力は {"input": str, "pred": str, "gold": str} の列で、全体精度、入力長の区分別精度、
頻出する (gold, pred) 誤り組、参照データとの入力長分布のずれを返す。
ファイル入出力・ネットワークには一切触れず、標準ライブラリのみに依存する。
"""

from collections import Counter


# 入力長の区分。上限は各区分に含まれる最大長（None は上限なし）。
LENGTH_BUCKETS = (
    ("0-10", 0, 10),
    ("11-50", 11, 50),
    ("51-200", 51, 200),
    ("201+", 201, None),
)

# 頻出誤り組の上位件数。
TOP_ERROR_PAIR_LIMIT = 10

REQUIRED_KEYS = ("input", "pred", "gold")


# _validate_records
# {
#   "責務": "検証対象のレコード列が仕様どおりの形かを確かめる。",
#   "処理": "records が list であることを確かめ、各要素が dict で input・pred・gold の 3 キーを持ち、それぞれが str であることを順に検査する。不正があれば最初の不正を日本語の ValueError で知らせる。",
#   "引数": {
#     "records": "検証対象のレコード列。"
#   },
#   "戻り値": "なし。",
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "records が list でない、要素が dict でない、キーが欠けている、値が str でない場合は ValueError。",
#   "補足": "余分なキーは無視する。"
# }
def _validate_records(records) -> None:
    # 列そのものの型を先に確かめる。
    if not isinstance(records, list):
        raise ValueError("records は list でなければなりません。")
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValueError(f"records[{index}] は dict でなければなりません。")
        for key in REQUIRED_KEYS:
            if key not in record:
                raise ValueError(f"records[{index}] に必須キー '{key}' がありません。")
            if not isinstance(record[key], str):
                raise ValueError(f"records[{index}] の '{key}' は str でなければなりません。")


# _validate_reference_inputs
# {
#   "責務": "参照データの入力文字列列が仕様どおりの形かを確かめる。",
#   "処理": "reference_inputs が空でない list であることを確かめ、各要素が str であることを検査する。",
#   "引数": {
#     "reference_inputs": "参照データの入力文字列の列。"
#   },
#   "戻り値": "なし。",
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "list でない、空である、要素が str でない場合は ValueError。",
#   "補足": "空の参照では min..max の範囲が定まらないため、ずれの判定ができず拒否する。"
# }
def _validate_reference_inputs(reference_inputs) -> None:
    # 参照は範囲を決めるために必ず 1 件以上必要とする。
    if not isinstance(reference_inputs, list):
        raise ValueError("reference_inputs は list でなければなりません。")
    if len(reference_inputs) == 0:
        raise ValueError("reference_inputs は 1 件以上必要です。")
    for index, text in enumerate(reference_inputs):
        if not isinstance(text, str):
            raise ValueError(f"reference_inputs[{index}] は str でなければなりません。")


# length_bucket_label
# {
#   "責務": "入力文字数から、その入力が属する長さ区分の名前を返す。",
#   "処理": "LENGTH_BUCKETS を先頭から見て、長さが区分の下限以上かつ上限以下（上限なしなら無条件）に入る区分名を返す。",
#   "引数": {
#     "length": "入力の文字数（0 以上の int）。"
#   },
#   "戻り値": "区分名（'0-10'・'11-50'・'51-200'・'201+' のいずれか）。",
#   "副作用": "なし。",
#   "エラー": "length が int でない、または負数の場合は ValueError。",
#   "補足": "区分は 0-10・11-50・51-200・201+ で、境界値は各区分の上限に含める。"
# }
def length_bucket_label(length: int) -> str:
    # 文字数は 0 以上の整数だけを受け付ける。
    if isinstance(length, bool) or not isinstance(length, int) or length < 0:
        raise ValueError("length は 0 以上の int でなければなりません。")
    for label, low, high in LENGTH_BUCKETS:
        if length >= low and (high is None or length <= high):
            return label
    # LENGTH_BUCKETS は 0 以上を全て覆うため、ここには到達しない。
    raise ValueError("length を区分に割り当てられません。")


# _accuracy
# {
#   "責務": "正解数と件数から正解率を計算する。",
#   "処理": "total が 0 なら None を返し、それ以外は correct を total で割った値を返す。",
#   "引数": {
#     "correct": "正解した件数（0 以上の int）。",
#     "total": "全件数（0 以上の int）。"
#   },
#   "戻り値": "正解率（0.0 以上 1.0 以下の float）。件数が 0 なら None。",
#   "副作用": "なし。",
#   "エラー": "なし。呼び出し元で検証済みの値を前提とする。",
#   "補足": "件数 0 の区分を 0.0 と誤読させないため None を使う。"
# }
def _accuracy(correct: int, total: int):
    # 件数が 0 のときは割り算をせず None を返す。
    if total == 0:
        return None
    return correct / total


# _bucket_accuracy
# {
#   "責務": "レコード列を長さ区分ごとに数え、区分別の正解率を作る。",
#   "処理": "各レコードの input の文字数から区分名を求め、区分ごとに件数と正解数（pred == gold）を集計する。LENGTH_BUCKETS の全区分を必ず含める。",
#   "引数": {
#     "records": "検証済みのレコード列。"
#   },
#   "戻り値": "区分名をキー、{'count': 件数, 'correct': 正解数, 'accuracy': 正解率または None} を値とする dict。",
#   "副作用": "なし。",
#   "エラー": "なし。呼び出し元で検証済みの値を前提とする。",
#   "補足": "件数 0 の区分も 'count': 0 で含め、画面や比較で欠けないようにする。"
# }
def _bucket_accuracy(records: list) -> dict:
    # 全区分を先に 0 件で用意し、欠けた区分が出ないようにする。
    counts = {label: [0, 0] for label, _, _ in LENGTH_BUCKETS}
    for record in records:
        label = length_bucket_label(len(record["input"]))
        counts[label][0] += 1
        if record["pred"] == record["gold"]:
            counts[label][1] += 1
    result = {}
    for label, _, _ in LENGTH_BUCKETS:
        total, correct = counts[label]
        result[label] = {
            "count": total,
            "correct": correct,
            "accuracy": _accuracy(correct, total),
        }
    return result


# _top_error_pairs
# {
#   "責務": "誤り（pred != gold）の (gold, pred) 組を頻度順に上位 10 件まで集計する。",
#   "処理": "pred と gold が異なるレコードについて (gold, pred) の出現数を数える。出現数の多い順、同数なら gold、pred の昇順で並べ、先頭 TOP_ERROR_PAIR_LIMIT 件を返す。",
#   "引数": {
#     "records": "検証済みのレコード列。"
#   },
#   "戻り値": "{'gold': 正解, 'pred': 予測, 'count': 件数} の list。誤りが無ければ空の list。",
#   "副作用": "なし。",
#   "エラー": "なし。呼び出し元で検証済みの値を前提とする。",
#   "補足": "同数の並びを gold, pred の辞書順に固定し、実行ごとに結果が変わらないようにする。"
# }
def _top_error_pairs(records: list) -> list:
    # 誤りだけを (gold, pred) の組で数える。
    counter = Counter(
        (record["gold"], record["pred"])
        for record in records
        if record["pred"] != record["gold"]
    )
    # 件数の降順、同数なら (gold, pred) の昇順で安定させる。
    ordered = sorted(counter.items(), key=lambda item: (-item[1], item[0][0], item[0][1]))
    return [
        {"gold": gold, "pred": pred, "count": count}
        for (gold, pred), count in ordered[:TOP_ERROR_PAIR_LIMIT]
    ]


# _drift_check
# {
#   "責務": "検証対象の入力長分布が参照データの分布から外れていないかを調べる。",
#   "処理": "参照入力の文字数の最小・最大を求め、検証対象の入力長の平均を計算する。検証対象のうち長さが参照の min 未満または max 超えの件数の割合を求める。",
#   "引数": {
#     "records": "検証済みのレコード列。",
#     "reference_inputs": "検証済みの参照入力文字列の列（空でない）。"
#   },
#   "戻り値": "mean_length（検証対象の平均文字数、件数 0 なら None）、reference_mean_length（参照の平均文字数）、reference_min、reference_max、outside_ratio（範囲外の割合、件数 0 なら None）を持つ dict。",
#   "副作用": "なし。",
#   "エラー": "なし。呼び出し元で検証済みの値を前提とする。",
#   "補足": "範囲の境界値は参照の min・max を含む通常範囲とみなし、その外側だけを範囲外として数える。"
# }
def _drift_check(records: list, reference_inputs: list) -> dict:
    # 参照側の長さの範囲と平均を先に求める。
    reference_lengths = [len(text) for text in reference_inputs]
    ref_min = min(reference_lengths)
    ref_max = max(reference_lengths)
    reference_mean = sum(reference_lengths) / len(reference_lengths)
    # 検証対象の長さを集計する。
    lengths = [len(record["input"]) for record in records]
    if not lengths:
        return {
            "mean_length": None,
            "reference_mean_length": reference_mean,
            "reference_min": ref_min,
            "reference_max": ref_max,
            "outside_ratio": None,
        }
    outside = sum(1 for length in lengths if length < ref_min or length > ref_max)
    return {
        "mean_length": sum(lengths) / len(lengths),
        "reference_mean_length": reference_mean,
        "reference_min": ref_min,
        "reference_max": ref_max,
        "outside_ratio": outside / len(lengths),
    }


# build_validation_report
# {
#   "責務": "推論結果の検証レポートを 1 つの dict にまとめて返す。",
#   "処理": "records と reference_inputs を検証し、全体の件数・正解数・正解率、長さ区分別の正解率、頻出誤り組の上位 10 件、参照データとの入力長ずれを計算して dict にまとめる。",
#   "引数": {
#     "records": "{'input': str, 'pred': str, 'gold': str} の list。空でもよい。",
#     "reference_inputs": "参照データの入力文字列の list。1 件以上必要。"
#   },
#   "戻り値": {
#     "total": "全件数。",
#     "correct": "pred == gold の件数。",
#     "accuracy": "全体の正解率（件数 0 なら None）。",
#     "bucket_accuracy": "長さ区分名をキーとする区分別の集計（_bucket_accuracy の形）。",
#     "top_error_pairs": "頻出誤り組の list（_top_error_pairs の形）。",
#     "drift": "入力長ずれの集計（_drift_check の形）。"
#   },
#   "副作用": "なし。引数を変更せず、ファイル入出力・ネットワークも行わない。",
#   "エラー": "records が list でない、要素の形が不正、reference_inputs が空または list でない場合は ValueError（日本語メッセージ）。",
#   "補足": "純粋関数で、同じ入力には常に同じ結果を返す。"
# }
def build_validation_report(records: list, reference_inputs: list) -> dict:
    # 入力を先に検証し、不正な値で集計を始めない。
    _validate_records(records)
    _validate_reference_inputs(reference_inputs)
    total = len(records)
    correct = sum(1 for record in records if record["pred"] == record["gold"])
    return {
        "total": total,
        "correct": correct,
        "accuracy": _accuracy(correct, total),
        "bucket_accuracy": _bucket_accuracy(records),
        "top_error_pairs": _top_error_pairs(records),
        "drift": _drift_check(records, reference_inputs),
    }
