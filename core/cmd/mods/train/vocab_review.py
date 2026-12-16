# 単語の次の復習日を求める（U4714）。覚えた日と正答の有無を受け取り、次に復習する日を返す。
# 外部への通信・現在日時の取得・保存は行わない（基準の日は呼び出し側が渡す）。
# {"責務":{"module":"覚えた日と正答の有無から、次の復習日を段階の日数で求める"},
#  "処理":["_parse_date: YYYY-MM-DD の文字列を日付にする","next_review_date: 正答なら段階を一つ進め、誤答なら段階を 0 に戻し、段階の日数を足す"],
#  "補足":"判断: 段階の日数は 1・3・7・14・30・60 日とする。段階は 0〜5 の整数で、既定値は 0（初めて覚えた時）。最後の段階で正答した時は段階を据え置く。"}
import datetime
import re

_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_INTERVAL_DAYS = [1, 3, 7, 14, 30, 60]
_LAST_STAGE = len(_INTERVAL_DAYS) - 1


# {"責務":{"_parse_date":"YYYY-MM-DD の文字列を日付に変換し、形式や日付が不正なら拒否する"},
#  "処理":["文字列が YYYY-MM-DD の形か確かめる","datetime.date で日付として有効か確かめる"],
#  "引数":{"text":"YYYY-MM-DD の文字列"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":"形式が違う、または存在しない日付の時は ValueError"}
def _parse_date(text):
    # 文字列でない値や形式の違う値は、推測せずに拒否する
    if not isinstance(text, str) or not _DATE_PATTERN.match(text):
        raise ValueError("日付は YYYY-MM-DD の文字列で指定してください")
    # 存在しない日付（2 月 30 日など）は datetime が ValueError を出す
    return datetime.date.fromisoformat(text)


# {"責務":{"next_review_date":"覚えた日と正答の有無から、次の復習日と次の段階を求める"},
#  "処理":["覚えた日を日付にする","正答の値が真偽値か確かめ、段階が 0〜5 の整数か確かめる","正答なら段階を一つ進め（最後で止める）、誤答なら段階を 0 に戻す","段階の日数を覚えた日に足す"],
#  "引数":{"learned_date":"覚えた日または直前に復習した日（YYYY-MM-DD）","correct":"正答なら True、誤答なら False","stage":"今の段階（0〜5 の整数、既定値 0）"},
#  "戻り値":{"次の段階":"次の段階（整数）","復習日":"次に復習する日（YYYY-MM-DD）"},
#  "エラー":"日付の形式が不正、正答が真偽値でない、段階が範囲外または整数でない時は ValueError"}
def next_review_date(learned_date, correct, stage=0):
    learned = _parse_date(learned_date)
    if not isinstance(correct, bool):
        raise ValueError("正答は True か False で指定してください")
    # 真偽値は整数に見えても段階として扱わない
    if isinstance(stage, bool) or not isinstance(stage, int):
        raise ValueError("段階は整数で指定してください")
    if not 0 <= stage <= _LAST_STAGE:
        raise ValueError("段階は 0〜5 の範囲で指定してください")

    # 正答なら一つ進め（最後の段階では据え置く）、誤答なら最初からやり直す
    if correct:
        next_stage = min(stage + 1, _LAST_STAGE)
    else:
        next_stage = 0

    review = learned + datetime.timedelta(days=_INTERVAL_DAYS[next_stage])
    return {"次の段階": next_stage, "復習日": review.isoformat()}
