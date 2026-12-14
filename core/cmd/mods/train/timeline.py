# 年表の Recipe。本文から西暦の年月日を取り出し、日付の昇順に並べる。神経の重みは使わない。
# {"責務":{"module":"本文の西暦の年月日（年月日・スラッシュ・ハイフン）を取り出し、日付順に並べる"},
#  "処理":["extract_dates: 本文から西暦の年月日を出現順に読む","不正な日付（2 月 30 日など）は除く","sort_events: 日付の昇順に並べ、同じ日付は出現順を保つ"],
#  "補足":"年だけの表記は対象外。和暦・曜日・時刻は扱わない。標準ライブラリの re と datetime だけを使う。"}
import re
from datetime import date

# 西暦の年月日の三つの表記（2026年12月14日、2026/12/14、2026-12-14）を一つの正規表現で拾う。
# 前後が数字の並びの一部になっている時は拾わない（12026/12/14 などを除く）。
_DATE_PATTERN = re.compile(
    r"(?<!\d)"
    r"(?:(\d{4})年(\d{1,2})月(\d{1,2})日"
    r"|(\d{4})/(\d{1,2})/(\d{1,2})"
    r"|(\d{4})-(\d{1,2})-(\d{1,2}))"
    r"(?!\d)"
)


# {"責務":{"extract_dates":"本文から西暦の年月日を出現順に取り出し、存在する日付だけを返す"},
#  "処理":["正規表現で三つの表記の一致を出現順に読む","表記ごとに年・月・日の数字を取り出す","datetime.date で日付を作り、不正な日付は除く"],
#  "引数":{"text":"年月日を探す文字列"},
#  "戻り値":"datetime.date の一覧（出現順。同じ日付が複数あれば、そのまま複数入る）",
#  "エラー":"エラーにはしない。不正な日付（2 月 30 日など）は黙って除く",
#  "補足":["年だけ（2026年 など）は対象外","text が文字列でなければ TypeError になる"]}
def extract_dates(text):
    out = []
    # 本文の中の一致を先頭から順に見る（finditer は出現順になる）
    for m in _DATE_PATTERN.finditer(text):
        # 一致したどの表記かで、年・月・日の数字の位置が変わる
        if m.group(1) is not None:
            groups = m.group(1), m.group(2), m.group(3)
        elif m.group(4) is not None:
            groups = m.group(4), m.group(5), m.group(6)
        else:
            groups = m.group(7), m.group(8), m.group(9)
        try:
            out.append(date(int(groups[0]), int(groups[1]), int(groups[2])))
        except ValueError:
            # 存在しない日付（2 月 30 日や 0 年など）は除く
            continue
    return out


# {"責務":{"sort_events":"日付つきの出来事を日付の昇順に並べる。同じ日付は元の出現順を保つ"},
#  "処理":["各要素の先頭（日付）を比べて昇順に並べる","Python の sorted は安定なので同日の順序は崩れない"],
#  "引数":{"events":"(日付, 内容) の組の一覧。日付は datetime.date"},
#  "戻り値":"同じ組の一覧を日付の昇順に並べたもの（新しい list。入力は変えない）",
#  "補足":["内容は何でもよく、並べ替えには使わない","同日の並びは入力の出現順のまま"]}
def sort_events(events):
    # 先頭の要素（日付）だけで比べる。sorted は安定なので同じ日付は入力の順が残る
    return sorted(events, key=lambda e: e[0])
