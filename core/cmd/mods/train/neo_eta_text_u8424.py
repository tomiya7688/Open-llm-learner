# 判断: 範囲外（秒数が 0 以下や有限でない、残りが負）は ValueError、型違い（bool を含む）は TypeError とする。分は切り捨て、1 分未満は「約 1分未満」とする。
import math


# {"責務": "残り時間の目安を日本語の一行にする", "処理": "秒数と残りステップ数の積を分に切り捨て、1 分未満なら「約 1分未満」、それ以外は「約 H時間 M分」の形で返す", "引数": {"sec_per_step": "1 ステップの秒数。0 より大きい有限な数", "remaining": "残りステップ数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "sec_per_step が数値でない、または remaining が int でない（bool を含む）", "ValueError": "sec_per_step が 0 以下または有限でない、または remaining が負"}}
def neo_eta_text_u8424(sec_per_step: float, remaining: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(sec_per_step, bool) or not isinstance(sec_per_step, (int, float)):
        raise TypeError("sec_per_step は数値で指定してください")
    if isinstance(remaining, bool) or not isinstance(remaining, int):
        raise TypeError("remaining は int で指定してください")
    # 値の範囲を確認する
    if isinstance(sec_per_step, float) and not math.isfinite(sec_per_step):
        raise ValueError("sec_per_step は有限な値である必要があります")
    if sec_per_step <= 0:
        raise ValueError("sec_per_step は 0 より大きい必要があります")
    if remaining < 0:
        raise ValueError("remaining は 0 以上である必要があります")
    # 残りの総秒数から分を切り捨てて求める
    total_minutes = math.floor(sec_per_step * remaining / 60)
    # 1 分未満は専用の表示にする
    if total_minutes < 1:
        return "約 1分未満"
    hours, minutes = divmod(total_minutes, 60)
    return f"約 {hours}時間 {minutes}分"
