# 判断: 応答の速さは 50 以上を「速い」、10 以上 50 未満を「普通」、10 未満を「遅い」とする。負と NaN・無限大は ValueError、bool は数値として扱わず TypeError とする。
import math


# {"責務": {"reply_speed_text": "応答の速さ（トークン/秒）を「速い」「普通」「遅い」の文字列にする"}, "処理": ["speed の型を確かめる（bool を含む）", "speed が 0 以上の有限な数か確かめる", "50 以上なら「速い」、10 以上 50 未満なら「普通」、10 未満なら「遅い」を選ぶ"], "引数": {"speed": "応答の速さ（トークン/秒）。0 以上の有限な int または float（bool 不可）"}, "戻り値": {"文字列": "「速い」「普通」「遅い」のいずれか"}, "エラー": {"TypeError": "speed が int または float でない（bool を含む）", "ValueError": "speed が負、または NaN や無限大"}}
def reply_speed_text(speed: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(speed, bool) or not isinstance(speed, (int, float)):
        raise TypeError("speed は数値で指定してください")
    # 負と有限でない値を弾く（NaN は比較が偽になるため有限性を別に確かめる）
    if not math.isfinite(speed) or speed < 0:
        raise ValueError("speed は 0 以上の有限な値である必要があります")
    # 区分ごとに文字列を選ぶ
    if speed >= 50:
        return "速い"
    if speed >= 10:
        return "普通"
    return "遅い"
