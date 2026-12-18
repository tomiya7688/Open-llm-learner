# 判断: 純粋関数。副作用なし。
# {"責務":"エージェントの残りの予算を「残り N.N」の文字列にする","処理":"remaining の型と範囲を確かめ、小数 2 桁の文字列を組み立てる","引数":"remaining は残りの予算（float、0 以上。int も可）","戻り値":"「残り N.NN」の文字列（小数 2 桁）","エラー":"型が違う（bool と文字列を含む）時は TypeError。負、NaN、無限大の時は ValueError"}
import math


# {"責務":"残りの予算の金額を、数値（bool を除く）で 0 以上の有限な値として確かめる","処理":"型を確かめ、NaN・無限大・負を拒否する","引数":"remaining は残りの予算、name は例外メッセージに使う引数名","戻り値":"なし（問題があれば例外を投げる）","エラー":"型が違う時は TypeError。NaN、無限大、負の時は ValueError"}
def _check_remaining(remaining, name):
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(remaining, bool) or not isinstance(remaining, (int, float)):
        raise TypeError(f"{name} は数値で指定してください")
    # 表示できない値（NaN・無限大）は拒否する
    if not math.isfinite(remaining):
        raise ValueError(f"{name} は有限な値である必要があります")
    if remaining < 0:
        raise ValueError(f"{name} は 0 以上である必要があります")


# {"責務":"残りの予算を「残り N.NN」の文字列にする","処理":"remaining を検査し、小数 2 桁で文字列にする","引数":"remaining は残りの予算（float、0 以上）","戻り値":"「残り N.NN」の文字列","エラー":"型が違う時は TypeError。負、NaN、無限大の時は ValueError"}
def neo_agent_budget_text(remaining: float) -> str:
    _check_remaining(remaining, "remaining")
    return f"残り {remaining:.2f}"
