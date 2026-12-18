# 判断: 純粋関数。副作用なし。
# {"責務":"エージェントの見込みの費用が上限以下かを確かめる","処理":"cost と limit の型と範囲を確かめ、cost が limit を超えたら問題「見込みの費用が上限超え」を入れる","引数":"cost は見込みの費用（float、0 以上。int も可）、limit は上限（float、0 以上。int も可）","戻り値":"{\"ok\": 上限以下なら True, \"problems\": 問題の一覧（日本語の文字列）}","エラー":"型が違う（bool と文字列を含む）時は TypeError。負、または NaN の時は ValueError"}
import math


# {"責務":{"_check_amount":"費用の値を検査し、数値（bool を除く）で 0 以上かつ NaN でないことを確かめる"},"処理":"bool と非数を TypeError にし、NaN と負を ValueError にする","引数":"value は検査する値、name は例外メッセージに使う引数名","戻り値":"なし（問題があれば例外を投げる）","エラー":"型が違う時は TypeError、NaN または負の時は ValueError"}
def _check_amount(value, name):
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は数値で指定してください")
    # NaN は大小を比べられないので拒否する
    if math.isnan(value):
        raise ValueError(f"{name} は NaN にできません")
    if value < 0:
        raise ValueError(f"{name} は 0 以上である必要があります")


# {"責務":"見込みの費用が上限以下かを確かめる","処理":"cost と limit を検査し、cost が limit を超えたら問題を入れる","引数":"cost は見込みの費用（float、0 以上）、limit は上限（float、0 以上）","戻り値":"{\"ok\": 上限以下なら True, \"problems\": 問題の一覧（日本語の文字列）}","エラー":"型が違う時は TypeError。負、または NaN の時は ValueError"}
def neo_agent_cost_guard_check(cost: float, limit: float) -> dict:
    _check_amount(cost, "cost")
    _check_amount(limit, "limit")
    # 上限を超えたら問題に加える（同じ額は ok）
    problems = []
    if cost > limit:
        problems.append("見込みの費用が上限超え")
    return {"ok": not problems, "problems": problems}
