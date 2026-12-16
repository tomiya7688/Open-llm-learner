# 日付から月齢（小数第一位）と月の形の名前を求める（U5011）。日付は YYYY-MM-DD の文字列で受け取る。
# 外部への通信・保存は行わない。
# {"責務":{"module":"日付から月齢と月の形の名前を求める"},
#  "処理":["_parse_date: YYYY-MM-DD の形式と年の範囲を確かめ、日付にする","lunar_phase: 基準の新月からの日数を朔望月で割った余りを月齢にし、八つの形に分ける"],
#  "補足":"判断（設計書に無い値を仮に決めた）: 基準の新月は 2000-01-06 18:14（UTC）とし、0 時からの差として 0.76 日を補正する。朔望月は 29.530588853 日。月の形は八区分（各約 3.69 日）で、区分の中心を新月・上弦の月などに置く。年の範囲は 1900〜2100 年とする。"}
import datetime
import re

# 朔望月の日数（日）
SYNODIC_MONTH = 29.530588853
# 基準の新月の日付（UTC）
REFERENCE_DATE = datetime.date(2000, 1, 6)
# 基準の新月の時刻（18:14 UTC）を 0 時からの日数に直した補正
REFERENCE_OFFSET_DAYS = 0.76
# 月の形の名前（新月から一周する順）
PHASE_NAMES = (
    "新月",
    "三日月",
    "上弦の月",
    "十日余りの月",
    "満月",
    "十六夜の月",
    "下弦の月",
    "二十日余りの月",
)
# 受け付ける年の範囲
MIN_YEAR = 1900
MAX_YEAR = 2100
# YYYY-MM-DD の形式だけを受け付ける
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# {"責務":{"_parse_date":"YYYY-MM-DD の文字列を日付に直し、形式と年の範囲を確かめる"},
#  "処理":["文字列でなければ拒否する","正規表現で形式を確かめる","datetime.date で存在する日付か確かめる","年が範囲外なら拒否する"],
#  "引数":{"date_str":"確かめる日付の文字列（YYYY-MM-DD）"},
#  "戻り値":{"date":"日付（datetime.date）"},
#  "エラー":"文字列でない、形式が違う、存在しない日付、範囲外の年の時は ValueError"}
def _parse_date(date_str):
    if not isinstance(date_str, str):
        raise ValueError("日付は文字列（YYYY-MM-DD）で指定してください")
    if not _DATE_PATTERN.match(date_str):
        raise ValueError("日付は YYYY-MM-DD の形式で指定してください")
    # 存在しない日付（2 月 30 日など）は datetime が ValueError を送出する
    parsed = datetime.date(int(date_str[0:4]), int(date_str[5:7]), int(date_str[8:10]))
    if parsed.year < MIN_YEAR or parsed.year > MAX_YEAR:
        raise ValueError("年は " + str(MIN_YEAR) + " 年から " + str(MAX_YEAR) + " 年の範囲で指定してください")
    return parsed


# {"責務":{"lunar_phase":"日付から月齢を小数第一位で求め、八つの形の名前を付けて返す"},
#  "処理":["日付を検査して基準の新月からの日数を求める","補正して朔望月で割った余りを月齢にし、小数第一位に丸める","月齢を八区分のどれに入るか決めて名前を付ける"],
#  "引数":{"date_str":"日付の文字列（YYYY-MM-DD、1900〜2100 年）"},
#  "戻り値":{"月齢":"月齢（日、小数第一位の数値、0 以上 朔望月未満）","月の形":"新月・三日月・上弦の月・十日余りの月・満月・十六夜の月・下弦の月・二十日余りの月のいずれか"},
#  "エラー":"日付の形式が不正、存在しない日付、範囲外の年の時は ValueError"}
def lunar_phase(date_str):
    target = _parse_date(date_str)

    # 基準の新月からの経過日数（0 時基準）から補正を引き、朔望月の余りを求める
    elapsed_days = (target - REFERENCE_DATE).days - REFERENCE_OFFSET_DAYS
    age = elapsed_days % SYNODIC_MONTH
    age_rounded = round(age, 1)

    # 新月を区分の中心に置くため、半区分ずらしてから八等分する
    segment = SYNODIC_MONTH / len(PHASE_NAMES)
    index = int((age + segment / 2) % SYNODIC_MONTH / segment) % len(PHASE_NAMES)

    return {"月齢": age_rounded, "月の形": PHASE_NAMES[index]}
