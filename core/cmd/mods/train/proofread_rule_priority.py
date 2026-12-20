# 校正ルールの候補のうち、重なる範囲を優先度で一つに決める（Q104）。外部への通信や保存は行わない。
# 半開区間 [start, end) が交わる候補は、優先度の大きい方を残す。同じ優先度なら入力で先に書かれた方を残す。
# {"責務":{"module":"校正ルールの候補の重なりを優先度で解決する"},
#  "処理":["_validate_match: 各候補の key・型・範囲を確かめる","resolve_proofread_rules: 優先度の高い順に、既に残したものと交わらない候補を残す","結果を start の昇順に並べる"],
#  "補足":"空の範囲（start == end）は、どの範囲とも交わらないので常に残す。"}


# {"責務":{"_validate_match":"一つの候補が必要な key と正しい型・範囲を持つか確かめる"},
#  "処理":["必要な key が全てあるか確かめる","start・end・priority が int（bool 除く）か確かめる","rule が str か確かめる","start < 0 または start > end なら拒否する"],
#  "引数":{"match":"候補の辞書（start, end, priority, rule を持つ）","index":"入力内の位置（エラー文に使う）"},
#  "戻り値":{"なし":"検査だけを行う"},
#  "エラー":"key がない、型が違う、start < 0、start > end の時は ValueError"}
def _validate_match(match, index):
    # 辞書でない要素は key を調べられないので拒否する
    if not isinstance(match, dict):
        raise ValueError(f"候補 {index} は辞書で指定してください")

    # 必要な key が一つでも欠けていれば、推測せずに拒否する
    for key in ("start", "end", "priority", "rule"):
        if key not in match:
            raise ValueError(f"候補 {index} に {key} がありません")

    # bool は int の一種なので、整数として扱わないように除く
    for key in ("start", "end", "priority"):
        value = match[key]
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"候補 {index} の {key} は整数で指定してください")
    if not isinstance(match["rule"], str):
        raise ValueError(f"候補 {index} の rule は文字列で指定してください")

    # 範囲の向きと下限を確かめる（空の範囲 start == end は許す）
    if match["start"] < 0:
        raise ValueError(f"候補 {index} の start は 0 以上で指定してください")
    if match["start"] > match["end"]:
        raise ValueError(f"候補 {index} の start は end 以下で指定してください")


# {"責務":{"_overlaps":"二つの半開区間 [start, end) が交わるかを判定する"},
#  "処理":["どちらかが空の範囲なら交わらないとする","両方が空でなければ start < 相手の end かつ 相手の start < end で判定する"],
#  "引数":{"a":"候補の辞書","b":"候補の辞書"},
#  "戻り値":{"交わる":"交わるなら True、交わらないなら False"},
#  "補足":"空の範囲は、どの範囲とも共通部分を持たないので交わらないとする。"}
def _overlaps(a, b):
    # 空の範囲は共通部分を持たないので、どの候補とも交わらない
    if a["start"] == a["end"] or b["start"] == b["end"]:
        return False
    return a["start"] < b["end"] and b["start"] < a["end"]


# {"責務":{"resolve_proofread_rules":"重なる校正ルールの候補を優先度で一つに決め、start の昇順で返す"},
#  "処理":["全候補を検査する","優先度の高い順（同じなら入力の順）に並べる","既に残した候補と交わらないものだけ残す","残した候補を start の昇順（同じなら end、入力の順）に並べる"],
#  "引数":{"matches":"候補の列。各要素は {\"start\", \"end\", \"priority\", \"rule\"}"},
#  "戻り値":{"解決後の候補":"重ならない候補の列。start の昇順。各要素は入力の辞書の複製"},
#  "副作用":"入力の辞書や列は変更しない",
#  "エラー":"要素が辞書でない、key がない、型が違う、start < 0、start > end の時は ValueError",
#  "補足":"優先度の高い候補から順に残すので、高い候補は低い候補と重なっても必ず残る。"}
def resolve_proofread_rules(matches):
    # 先に全件を検査し、途中で不正な要素があっても一部だけ返すことはしない
    for index, match in enumerate(matches):
        _validate_match(match, index)

    # 入力の位置を付けて、優先度の高い順（同じ優先度は入力の先の順）に並べる
    ordered = sorted(
        enumerate(matches),
        key=lambda pair: (-pair[1]["priority"], pair[0]),
    )

    # 残した候補を（入力の位置, 辞書の複製）で保持する
    kept = []
    for position, match in ordered:
        # 既に残したものと交わらない候補だけを残す
        if any(_overlaps(match, other) for _, other in kept):
            continue
        kept.append((position, dict(match)))

    # 出力は start の昇順。同じ start は end の順、さらに入力の順で安定させる
    kept.sort(key=lambda pair: (pair[1]["start"], pair[1]["end"], pair[0]))
    return [match for _, match in kept]
