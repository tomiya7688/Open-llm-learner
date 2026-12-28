# 利用の傾向（どの use が何回使われたか）を集計する純粋関数（Issue #85）。
# 利用記録は引数として渡されたデータだけを扱い、ログ出力・ファイル入出力・通信は行わない。
# 利用記録に含めてよいのは use（利用の名前）と count（回数）だけである。


# {"責務":"top が 1 以上の整数かを検査する","処理":["bool を除く int かを確かめる","1 未満なら ValueError にする"],"引数":{"top":"表示する上位の件数"},"戻り値":"検査を通った top","副作用":"なし","エラー":"整数でない、または 1 未満の時は ValueError"}
def _check_top(top):
    # bool は int の派生なので、先に除外する
    if isinstance(top, bool) or not isinstance(top, int):
        raise ValueError("top は整数で指定してください")
    if top < 1:
        raise ValueError("top は 1 以上で指定してください")
    return top


# {"責務":"records が列（list または tuple）かを検査する","処理":["list か tuple かを確かめる"],"引数":{"records":"利用記録の列"},"戻り値":"検査を通った records","副作用":"なし","エラー":"列でない時は ValueError"}
def _check_records(records):
    if not isinstance(records, (list, tuple)):
        raise ValueError("records は列で指定してください")
    return records


# {"責務":"1件の利用記録を検査し、use と count の組を返す","処理":["辞書で、キーが use と count の二つだけかを確かめる","use が空でない文字列かを確かめる","count が bool を除く 0 以上の整数かを確かめる"],"引数":{"index":"記録の位置（エラー文言に使う）","record":"利用記録の辞書"},"戻り値":"(use, count) の組","副作用":"なし","エラー":"形が合わない時は ValueError"}
def _check_record(index, record):
    if not isinstance(record, dict):
        raise ValueError(f"records[{index}] は辞書で指定してください")
    # 記録は use と count だけを持つ。余分な項目は個人情報を含みうるので受け付けない
    if set(record.keys()) != {"use", "count"}:
        raise ValueError(f"records[{index}] は use と count の二つだけを持つ辞書で指定してください")
    use = record["use"]
    if not isinstance(use, str) or use.strip() == "":
        raise ValueError(f"records[{index}] の use は空でない文字列で指定してください")
    count = record["count"]
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError(f"records[{index}] の count は整数で指定してください")
    if count < 0:
        raise ValueError(f"records[{index}] の count は 0 以上で指定してください")
    return use, count


# {"責務":"利用記録の列を、use ごとの回数・全体の合計・割合・上位の use にまとめる","処理":["top を検査する","records を検査する","同じ use の count を合計して counts を作る","合計と割合（四捨五入して小数点以下4桁、合計が0なら0.0）を求める","count の多い順、同数なら use の名前順に並べ、先頭 min(top, 件数) 件を取る"],"引数":{"records":"[{\"use\": 利用の名前, \"count\": 回数}] の列","top":"上位として返す件数（1 以上の整数、既定値 3）"},"戻り値":"{\"total\": 合計, \"counts\": {use: 回数}, \"shares\": {use: 割合}, \"top\": [use の名前]}","副作用":"なし。引数の records は書き換えない","エラー":"入力の形が合わない時は ValueError（日本語の文言）"}
def profile(records, top=3):
    top = _check_top(top)
    rows = _check_records(records)

    # 同じ use の回数を一つにまとめる
    counts = {}
    for index, record in enumerate(rows):
        use, count = _check_record(index, record)
        counts[use] = counts.get(use, 0) + count

    total = sum(counts.values())
    # 合計が 0 の時は割り算をせず、全件の割合を 0.0 にする
    shares = {use: (round(count / total, 4) if total else 0.0) for use, count in counts.items()}

    # 回数の多い順、同数なら名前の順に並べる（結果を決まった順番にする）
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    limit = min(top, len(ranked))
    return {
        "total": total,
        "counts": counts,
        "shares": shares,
        "top": [use for use, _ in ranked[:limit]],
    }
