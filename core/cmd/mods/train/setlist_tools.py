#!/usr/bin/env python3
# 曲目の並べ替えと合計時間（U3605）。曲名・季節・分数の列を季節順に並べ、合計時間と重複した曲名を返す純粋な関数。
# 標準ライブラリだけを使い、ファイルや外部には触れない。
from collections import Counter

# 季節の順（春・夏・秋・冬）。これ以外の季節は拒否する。
SEASON_ORDER = ("春", "夏", "秋", "冬")


# {"責務":{"_check_song":"曲の一つを検査し、曲名・季節・分数の組にする"},
#  "処理":["曲が 3 つの要素の列であることを確かめる","曲名が空でない文字列であることを確かめる","季節が春夏秋冬のいずれかであることを確かめる","分数が 0 以上の整数であることを確かめる（bool は整数として扱わない）"],
#  "引数":{"song":"曲（曲名, 季節, 分数）の列","index":"曲の番号（エラー文に使う）"},
#  "戻り値":"(曲名, 季節, 分数) の組",
#  "副作用":{},
#  "エラー":{"TypeError":"分数が整数でない時","ValueError":"曲の形が違う、曲名が空、季節が不明、分数が負の時"}}
def _check_song(song, index):
    if not isinstance(song, (list, tuple)) or len(song) != 3:
        raise ValueError(f"{index} 番目の曲は（曲名, 季節, 分数）の 3 つで指定してください")
    title, season, minutes = song
    if not isinstance(title, str) or title.strip() == "":
        raise ValueError(f"{index} 番目の曲名は空でない文字列で指定してください")
    if season not in SEASON_ORDER:
        raise ValueError(f"{index} 番目の季節が不明です（春・夏・秋・冬）: {season}")
    # 真偽値は分数として扱わない。
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise TypeError(f"{index} 番目の分数は整数で指定してください")
    if minutes < 0:
        raise ValueError(f"{index} 番目の分数は 0 以上にしてください: {minutes}")
    return (title, season, minutes)


# {"責務":{"arrange_setlist":"曲目を季節順（春・夏・秋・冬）に並べ、合計時間と重複した曲名をまとめる"},
#  "処理":["各曲を検査する","季節の順の番号で安定に並べる（同じ季節の中は入力の順を保つ）","分数の合計を求め、時間と分に分ける","同じ曲名が 2 回以上ある曲名を、最初に現れた順に集める"],
#  "引数":{"songs":"曲（曲名, 季節, 分数）の列"},
#  "戻り値":{"songs":"季節順に並べた曲の列（各要素は {\"title\",\"season\",\"minutes\"}）","total_minutes":"合計の分数","hours":"合計の時間の部分","rest_minutes":"合計の分の部分（0 から 59）","text":"合計の表示文（例: 合計 2時間5分）","duplicates":"重複した曲名の列（最初に現れた順、重複は一度だけ）"},
#  "副作用":{},
#  "エラー":{"TypeError":"分数が整数でない時","ValueError":"曲の形が違う、曲名が空、季節が不明、分数が負の時"}}
def arrange_setlist(songs):
    checked = [_check_song(song, i) for i, song in enumerate(songs, start=1)]
    # sorted は安定なので、同じ季節の曲は入力の順を保つ。
    ordered = sorted(checked, key=lambda song: SEASON_ORDER.index(song[1]))
    total_minutes = sum(minutes for _, _, minutes in checked)
    hours, rest_minutes = divmod(total_minutes, 60)

    # 出現回数を数え、2 回以上の曲名を入力の順に集める。
    counts = Counter(title for title, _, _ in checked)
    duplicates = []
    for title, _, _ in checked:
        if counts[title] >= 2 and title not in duplicates:
            duplicates.append(title)

    return {
        "songs": [{"title": t, "season": s, "minutes": m} for t, s, m in ordered],
        "total_minutes": total_minutes,
        "hours": hours,
        "rest_minutes": rest_minutes,
        "text": f"合計 {hours}時間{rest_minutes}分",
        "duplicates": duplicates,
    }
