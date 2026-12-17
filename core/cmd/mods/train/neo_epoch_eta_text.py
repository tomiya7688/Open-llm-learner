# 判断: 残り時間は分の四捨五入（.5 切り上げ）で整数分にし、時間と分に分けて表示する。0 分の場合は「約 0 分」、分が 0 の場合は「約 2 時間」の形にする。型違い（bool を含む）は TypeError、範囲外は ValueError とする。
import math


# {"責務": "残りエポックと 1 エポックの分数から残り時間の表示を作る", "処理": "総分数を四捨五入して整数にし、時間と分に分けて「約 2 時間 10 分」の形にする", "引数": {"remaining_epochs": "残りエポック数の int。0 以上", "minutes_per_epoch": "1 エポックの分数。0 より大きい有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "remaining_epochs が int でない、または minutes_per_epoch が数値でない（bool を含む）", "ValueError": "remaining_epochs が負、または minutes_per_epoch が 0 以下か有限でない"}}
def neo_epoch_eta_text(remaining_epochs: int, minutes_per_epoch: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(remaining_epochs, bool) or not isinstance(remaining_epochs, int):
        raise TypeError("remaining_epochs は int で指定してください")
    if isinstance(minutes_per_epoch, bool) or not isinstance(minutes_per_epoch, (int, float)):
        raise TypeError("minutes_per_epoch は数値で指定してください")
    # 値の範囲を確認する
    if remaining_epochs < 0:
        raise ValueError("remaining_epochs は 0 以上である必要があります")
    if not math.isfinite(minutes_per_epoch) or minutes_per_epoch <= 0:
        raise ValueError("minutes_per_epoch は 0 より大きい有限な値である必要があります")
    # 総分数を四捨五入（.5 は切り上げ）して整数の分にする
    total_minutes = math.floor(remaining_epochs * minutes_per_epoch + 0.5)
    hours, minutes = divmod(total_minutes, 60)
    # 時間と分の有無に応じて表示を組み立てる
    if hours == 0:
        return f"約 {minutes} 分"
    if minutes == 0:
        return f"約 {hours} 時間"
    return f"約 {hours} 時間 {minutes} 分"
