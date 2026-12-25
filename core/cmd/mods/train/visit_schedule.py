"""見守りの訪問の予定を整理する純粋な関数群（P912）。

訪問は {"name": str, "start": int, "end": int} の辞書で、時刻は 00:00 からの分（0〜1439）。
外部への接続や状態の保持はしない。
"""

# 時刻（分）の許容範囲の下限と上限。
_MINUTE_MIN = 0
_MINUTE_MAX = 1439

# 訪問の辞書に必須のキー。
_REQUIRED_KEYS = ("name", "start", "end")


# {"責務":"訪問の一覧を検証し、各訪問を正規化した辞書の一覧にする","処理":["visits が list か確認する","各要素が dict か確認する","必須キー・名前・時刻の型と範囲・start < end を確認する","検証済みの訪問を新しい辞書の一覧として返す"],"引数":{"visits":"訪問の辞書の一覧"},"戻り値":"name, start, end だけを持つ新しい辞書の一覧（入力の順序を保つ）","エラー":"visits が list でない、または要素が dict でない場合は TypeError。内容が不正な場合は日本語の理由を添えた ValueError"}
def _validate_visits(visits):
    # 入力が list であることを先に確かめる。
    if not isinstance(visits, list):
        raise TypeError("訪問の一覧は list で渡してください")
    if len(visits) == 0:
        raise ValueError("訪問の一覧が空です")

    normalized = []
    for index, visit in enumerate(visits):
        if not isinstance(visit, dict):
            raise TypeError(f"{index} 番目の訪問は dict で渡してください")

        # 必須キーの欠落を確かめる。
        for key in _REQUIRED_KEYS:
            if key not in visit:
                raise ValueError(f"{index} 番目の訪問に '{key}' がありません")

        name = visit["name"]
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError(f"{index} 番目の訪問の名前が空です")

        start = visit["start"]
        end = visit["end"]
        # bool は int の部分類なので、真偽値を時刻として受け付けないよう除外する。
        for label, value in (("start", start), ("end", end)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{index} 番目の訪問の {label} は整数で指定してください")
            if value < _MINUTE_MIN or value > _MINUTE_MAX:
                raise ValueError(
                    f"{index} 番目の訪問の {label} は {_MINUTE_MIN} から {_MINUTE_MAX} の範囲で指定してください"
                )

        if start >= end:
            raise ValueError(f"{index} 番目の訪問は start が end より前である必要があります")

        normalized.append({"name": name, "start": start, "end": end})
    return normalized


# {"責務":"訪問を開始時刻の順に並べて返す","処理":["visits を検証する","start の昇順に並べる（同じ開始時刻は入力の順を保つ）","name, start, end の辞書の一覧を返す"],"引数":{"visits":"訪問の辞書の一覧"},"戻り値":"開始時刻の昇順に並んだ {name, start, end} の辞書の一覧","エラー":"_validate_visits と同じ。TypeError または日本語の理由の ValueError"}
def arrange_visits(visits):
    normalized = _validate_visits(visits)
    # sorted は安定ソートなので、同じ開始時刻の訪問は入力の順を保つ。
    return sorted(normalized, key=lambda visit: visit["start"])


# {"責務":"時間の重なる訪問の組を検出する","処理":["visits を検証し、開始時刻の順に並べる","順に並んだ全ての組について重なりの長さ（min(end) - max(start)）を求める","重なりが正（端が接するだけは含まない）の組だけを返す"],"引数":{"visits":"訪問の辞書の一覧"},"戻り値":"{a, b, minutes} の辞書の一覧。a と b は訪問の名前、minutes は重なった分数（1以上）。該当が無ければ空の一覧","エラー":"_validate_visits と同じ。TypeError または日本語の理由の ValueError"}
def find_conflicts(visits):
    ordered = arrange_visits(visits)
    conflicts = []
    for i in range(len(ordered)):
        first = ordered[i]
        for j in range(i + 1, len(ordered)):
            second = ordered[j]
            # 開始時刻の順なので、second の開始が first の終了以上なら以後は重ならない。
            if second["start"] >= first["end"]:
                break
            overlap = min(first["end"], second["end"]) - max(first["start"], second["start"])
            if overlap > 0:
                conflicts.append({"a": first["name"], "b": second["name"], "minutes": overlap})
    return conflicts


# {"責務":"隣り合う訪問の間の空き時間を求める","処理":["visits を開始時刻の順に並べる","隣り合う組の空き時間（次の開始 - 前の終了）を求める","空き時間が正の組だけを返す（負は重なりとして find_conflicts が扱う）"],"引数":{"visits":"訪問の辞書の一覧"},"戻り値":"{from, to, minutes} の辞書の一覧。from は前の訪問の名前、to は次の訪問の名前、minutes は空き時間（1以上）。該当が無ければ空の一覧","エラー":"_validate_visits と同じ。TypeError または日本語の理由の ValueError"}
def gaps(visits):
    ordered = arrange_visits(visits)
    result = []
    for previous, following in zip(ordered, ordered[1:]):
        free = following["start"] - previous["end"]
        if free > 0:
            result.append({"from": previous["name"], "to": following["name"], "minutes": free})
    return result
