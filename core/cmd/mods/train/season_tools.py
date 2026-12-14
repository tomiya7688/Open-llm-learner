# 季節の菓子の暦（U2308）。月ごとの旬の語の一覧を利用者が引数で渡し、日付から季節の語を返す。
# 暦の表は持たない。標準ライブラリ（datetime）だけを使う。
# {"責務":{"module":"日付の月に対応する季節の語を、引数の暦から取り出す"},
#  "処理":["_parse_date: YYYY-MM-DD の文字列を date にする","_check_calendar: 暦が空でないことと語の形式を確かめる","season_word: 月の語を取り出し、表示文と語の一覧を返す","words_for_range: 期間内の各月の語を重複なしで集める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import datetime
import re

# 日付文字列の形式（YYYY-MM-DD）。桁数を固定して曖昧な表記を拒否する
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# 語どうしを続けて表示するときの区切り
_SEPARATOR = "、"


# {"責務":{"_parse_date":"YYYY-MM-DD の文字列を datetime.date にする"},
#  "処理":["文字列でなければ拒否する","桁数の形式を正規表現で確かめる","datetime.date で実在する日付かを確かめる"],
#  "引数":{"date_text":"YYYY-MM-DD 形式の日付文字列"},
#  "戻り値":"datetime.date",
#  "エラー":{"ValueError":"文字列でない・形式が違う・実在しない日付の場合"}}
def _parse_date(date_text):
    # 文字列以外は日付として扱わない
    if not isinstance(date_text, str):
        raise ValueError("日付は YYYY-MM-DD の文字列で指定してください")
    # 桁数が違う表記（2026-1-5 など）は受け付けない
    if not _DATE_PATTERN.match(date_text):
        raise ValueError("日付は YYYY-MM-DD の形式で指定してください")
    try:
        return datetime.datetime.strptime(date_text, "%Y-%m-%d").date()
    except ValueError:
        # 2 月 30 日のような実在しない日付もここで拒否する
        raise ValueError("実在しない日付です") from None


# {"責務":{"_check_calendar":"暦（月→語の一覧）が空でなく、語の形式が正しいことを確かめる"},
#  "処理":["暦が dict で空でないことを確かめる","キーが 1 から 12 の月の文字列であることを確かめる","値が語の空でない list であり、各語が空でない文字列であることを確かめる"],
#  "引数":{"calendar":"月（\"1\"〜\"12\"）をキーとし、語の一覧を値とする dict"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"暦が dict でない・空・キーや語の形式が不正な場合"}}
def _check_calendar(calendar):
    # 暦は dict で受け取る。それ以外は扱えない
    if not isinstance(calendar, dict):
        raise ValueError("暦は月から語の一覧への dict で指定してください")
    # 空の暦からは語を返せないので拒否する
    if not calendar:
        raise ValueError("暦が空です")
    for key, words in calendar.items():
        # キーは "1"〜"12" の月の文字列だけを認める
        if key not in {str(m) for m in range(1, 13)}:
            raise ValueError(f"暦の月の指定が不正です: {key!r}")
        # 語の一覧は空でない list で、各語は空でない文字列である必要がある
        if not isinstance(words, list) or not words:
            raise ValueError(f"暦の {key} 月の語は空でない一覧で指定してください")
        for word in words:
            if not isinstance(word, str) or not word:
                raise ValueError(f"暦の {key} 月の語が不正です")


# {"責務":{"season_word":"日付の月に対応する季節の語を、引数の暦から取り出す"},
#  "処理":["日付を検査して月を取り出す","暦を検査する","月の語の一覧をコピーし、「、」で続けた表示文を作る"],
#  "引数":{"date_text":"YYYY-MM-DD 形式の日付文字列","calendar":"月（\"1\"〜\"12\"）から語の一覧への dict"},
#  "戻り値":{"month":"月（1〜12 の整数）","words":"その月の語の一覧（コピー）","display":"語を「、」で続けた文字列"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"日付の形式が不正、暦が空や不正、その月の語が暦にない場合"}}
def season_word(date_text, calendar):
    # 日付を検査して月を得る
    d = _parse_date(date_text)
    # 暦の形式を確かめてから月の語を探す
    _check_calendar(calendar)
    key = str(d.month)
    # 暦に月の表がない場合は語を返せないので拒否する
    if key not in calendar:
        raise ValueError(f"暦に {d.month} 月の語がありません")
    # 呼び出し側が結果を変えても暦が変わらないように、一覧はコピーして返す
    words = list(calendar[key])
    return {"month": d.month, "words": words, "display": _SEPARATOR.join(words)}


# {"責務":{"words_for_range":"開始日から終了日までに含まれる月の語を、重複なしで集める"},
#  "処理":["両端の日付を検査し、開始が終了より後なら拒否する","開始月から終了月まで月を 1 つずつ進める","各月の語を season_word で取り出し、初出の順に重複を除いて集める"],
#  "引数":{"start":"期間の開始日（YYYY-MM-DD）","end":"期間の終了日（YYYY-MM-DD）","calendar":"月（\"1\"〜\"12\"）から語の一覧への dict"},
#  "戻り値":{"型":"list","内容":"期間内の月の語を初出順に並べ、重複を除いた一覧"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"日付の形式が不正、開始が終了より後、暦が不正、または期間内の月が暦にない場合"}}
def words_for_range(start, end, calendar):
    # 両端を検査して期間の順序を確かめる
    s = _parse_date(start)
    e = _parse_date(end)
    if s > e:
        raise ValueError("開始日は終了日以前にしてください")
    _check_calendar(calendar)
    result = []
    seen = set()
    # 年と月の組で開始月から終了月まで進める（日は見ない）
    year, month = s.year, s.month
    while (year, month) <= (e.year, e.month):
        # 月の初日を使って、その月の語を季節の語として取り出す
        entry = season_word(f"{year:04d}-{month:02d}-01", calendar)
        for word in entry["words"]:
            # 同じ語が複数の月にあっても一度だけ残す
            if word not in seen:
                seen.add(word)
                result.append(word)
        # 12 月の次は翌年の 1 月へ進める
        if month == 12:
            year, month = year + 1, 1
        else:
            month += 1
    return result
