# 判断: 日付は形（8桁の数字）だけを検査し、暦として実在するかは見ない。連番は1000以上ならそのまま桁を伸ばす。
# {"責務": "学習実行名を run-YYYYMMDD-NNN の形で作る", "処理": "日付の形と連番の範囲を検査し、連番を3桁以上の0埋めで整形して結合する", "引数": {"date": "8桁の数字の文字列（YYYYMMDD）", "seq": "1以上の整数（bool は不可）"}, "戻り値": "run-日付-連番 の文字列", "エラー": "date が文字列でない・seq が int でない場合は TypeError、date の形が不正・seq が1未満の場合は ValueError"}
import re

# 日付の形（半角数字8桁）を表す正規表現
_DATE_PATTERN = re.compile(r"[0-9]{8}")


def run_name(date: str, seq: int) -> str:
    # 型を先に検査する。bool は int の部分型なので個別に除外する
    if not isinstance(date, str):
        raise TypeError("date は str である必要があります")
    if isinstance(seq, bool) or not isinstance(seq, int):
        raise TypeError("seq は int である必要があります")

    # 形の検査。全体一致を要求し、末尾の改行なども不正として扱う
    if _DATE_PATTERN.fullmatch(date) is None:
        raise ValueError("date は8桁の数字（YYYYMMDD）である必要があります")
    if seq < 1:
        raise ValueError("seq は1以上である必要があります")

    # 連番は3桁の0埋め。1000以上は桁が増えるだけでそのまま出す
    return f"run-{date}-{seq:03d}"
