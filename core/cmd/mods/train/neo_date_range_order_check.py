# ISO 形式の日付範囲（"YYYY-MM-DD" の開始と終了）について、形式と暦上の実在を確かめ、開始が終了以前かを検査する。
# {"責務":"開始日と終了日の文字列を検査し、ok・日数・問題の一覧を dict で返す",
#  "処理":["各日付を正規表現で形式確認し、暦上に実在するかを確かめる","形式不正や実在しない日付は例外にせず problems に積む","両方が正しい時だけ開始と終了の前後を比べ、開始が後なら problems に積む","開始と終了が同じ日なら ok で日数 1 とする"],
#  "引数":{"start":"開始日の文字列（YYYY-MM-DD）","end":"終了日の文字列（YYYY-MM-DD）"},
#  "戻り値":{"型":"dict","内容":"ok（bool）、days（包含の日数、無効時は None）、problems（文字列の一覧）"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"例外":"送出しない。問題は problems に入れる"},
#  "補足":"日付の範囲は両端を含む（開始と終了の日を両方数える）"}
import datetime
import re

# 形式の確認に使う正規表現（数字は ASCII の 0-9 だけを許す）
_DATE_PATTERN = re.compile(r"^([0-9]{4})-([0-9]{2})-([0-9]{2})$")


# {"責務":"1つの日付文字列を、形式と暦上の実在の両面から解釈する","処理":["正規表現に合うか確かめ、合わなければ None を返す","年・月・日を整数にし、datetime.date で実在を確かめる","実在しない日付（例 2026-02-30）は None を返す"],"引数":{"text":"検査する日付の文字列"},"戻り値":{"型":"datetime.date か None","内容":"正しい日付なら date、形式不正または実在しなければ None"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"送出しない"},"補足":"うるう日（2024-02-29 など）は実在として扱う"}
def _parse_date(text: str) -> datetime.date | None:
    # 形式（YYYY-MM-DD）に合わなければ None
    match = _DATE_PATTERN.match(text)
    if match is None:
        return None
    # 年・月・日を整数にする
    year, month, day = (int(part) for part in match.groups())
    # 暦上に実在しない日付（月が 13 や 2 月 30 日など）は ValueError になるので None にする
    try:
        return datetime.date(year, month, day)
    except ValueError:
        return None


# {"責務":"開始日と終了日を検査し、日付範囲が正しいかを dict で返す","処理":["両方の日付を _parse_date で解釈し、失敗を problems に積む","両方が正しい時、開始が終了より後なら problems に積む","問題が無ければ包含の日数（終了 - 開始 + 1）を days にする"],"引数":{"start":"開始日の文字列（YYYY-MM-DD）","end":"終了日の文字列（YYYY-MM-DD）"},"戻り値":{"型":"dict","内容":"ok（problems が空の時 True）、days（問題が無い時の包含日数、それ以外は None）、problems（問題の説明の一覧）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"送出しない。形式不正・実在しない日付・開始が後の時は problems に入れる"},"補足":"start == end の時は ok で days は 1"}
def neo_date_range_order_check(start: str, end: str) -> dict:
    # 問題の説明を順に積む一覧
    problems: list[str] = []

    # 開始日と終了日をそれぞれ解釈する
    start_date = _parse_date(start)
    end_date = _parse_date(end)
    if start_date is None:
        problems.append("開始日が不正です（YYYY-MM-DD の実在する日付ではありません）: %s" % start)
    if end_date is None:
        problems.append("終了日が不正です（YYYY-MM-DD の実在する日付ではありません）: %s" % end)

    # 両方が正しい時だけ前後関係を確かめる
    days: int | None = None
    if start_date is not None and end_date is not None:
        if start_date > end_date:
            problems.append("開始日が終了日より後です: %s > %s" % (start, end))
        else:
            # 両端を含む日数（同じ日なら 1）
            days = (end_date - start_date).days + 1

    # 問題が無い時だけ ok にし、日数を返す
    ok = len(problems) == 0
    return {"ok": ok, "days": days if ok else None, "problems": problems}
