# 判断: 純粋関数。副作用なし。
import math


# {"責務":"整数の引数を、bool を除く int で下限以上であることを確かめる","処理":"型を確かめ、下限より小さければ例外を投げる","引数":"value は確かめる値、name は例外メッセージに使う引数名、minimum は下限の整数","戻り値":"なし（問題があれば例外を投げる）","エラー":"型が違う時は TypeError。下限より小さい時は ValueError"}
def _check_int_at_least(value, name, minimum):
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は整数で指定してください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上である必要があります")


# {"責務":"下書きの文字数が保存の上限以下かを確かめ、問題の一覧を返す","処理":"length と limit の型と範囲を確かめ、length が limit を超えたら問題の文を problems に入れる","引数":"length は下書きの文字数（int、0 以上）、limit は保存の上限（int、1 以上）","戻り値":"{ok: 真偽, problems: 文字列の一覧} の辞書。上限以下なら ok が真","エラー":"型が違う時は TypeError。length が 0 未満、limit が 1 未満の時は ValueError"}
def neo_chat_draft_save_check(length, limit):
    _check_int_at_least(length, "length", 0)
    _check_int_at_least(limit, "limit", 1)
    problems = []
    if length > limit:
        problems.append(f"下書きは {limit} 文字以内にしてください")
    return {"ok": not problems, "problems": problems}
