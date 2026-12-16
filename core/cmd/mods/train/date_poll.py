# 全員の空き日の突き合わせ（U4410）。各人の空いている日（YYYY-MM-DD）の一覧から、全員が空いている日を昇順で求める純粋な関数。
# 外部には接続せず、標準ライブラリだけを使う。不正な入力は ValueError で止め、日付を推測で補わない。
import datetime
import re

# 日付の書式。YYYY-MM-DD の十進数字だけを受け付ける。
_DATE_PATTERN = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")


# {"責務":"YYYY-MM-DD の文字列が、暦として存在する日付であることを確かめる",
#  "処理":["文字列であることを確かめる","書式を正規表現で確かめる","暦として正しいかを date.fromisoformat で確かめる","YYYY-MM-DD の文字列にして返す"],
#  "引数":{"where":"人の番号と項目（エラー文に使う）","text":"検査する日付の文字列"},
#  "戻り値":{"str":"検査した日付（YYYY-MM-DD）"},
#  "エラー":{"ValueError":"文字列でない、書式が正しくない、または暦として存在しない場合"},
#  "副作用":{}}
def _check_day(where, text):
    if not isinstance(text, str) or _DATE_PATTERN.match(text) is None:
        raise ValueError(f"{where} の日付 {text!r} は YYYY-MM-DD の文字列で指定してください")
    try:
        return datetime.date.fromisoformat(text).isoformat()
    except ValueError as exc:
        raise ValueError(f"{where} の日付 {text!r} は存在する日付で指定してください") from exc


# {"責務":"全員が空いている日を、昇順の YYYY-MM-DD の一覧で求める",
#  "処理":["各人の一覧が空でない list か tuple であることを確かめる","各人の日付を検査し、集合にする","全員の集合の共通部分を取る","昇順に並べて返す"],
#  "引数":{"schedules":"各人の空いている日の list（人ごとの list か tuple の list）"},
#  "戻り値":{"list[str]":"全員が空いている日の一覧（昇順、重複なし）"},
#  "エラー":{"ValueError":"人の一覧が空、各人の一覧が list か tuple でない、または日付が不正な場合"},
#  "副作用":{},
#  "補足":"一人でも空いていない日は含めない。空いている日が一人も無い人がいれば、結果は空の一覧になる"}
def common_free_days(schedules):
    if not isinstance(schedules, (list, tuple)):
        raise ValueError("各人の空いている日は list か tuple で指定してください")
    if len(schedules) == 0:
        raise ValueError("人が一人もいません")
    common = None
    for i, days in enumerate(schedules):
        where = f"{i} 番目の人"
        if not isinstance(days, (list, tuple)):
            raise ValueError(f"{where} の空いている日は list か tuple で指定してください")
        # 重複する日付は集合で一つにまとめる
        free = {_check_day(where, day) for day in days}
        # 最初の人の集合から始めて、全員の集合で絞り込む
        common = free if common is None else common & free
    return sorted(common)
