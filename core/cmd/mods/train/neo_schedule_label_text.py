# 判断: 時刻は HH:MM（00:00〜23:59）の二桁形式だけを受け付ける。全角数字や一桁の時・分は形式違いとして ValueError とする。正規表現は ASCII の数字だけに限定する。
import re


# {"責務": "実行の予定を「毎日 HH:MM」の表示にする", "処理": "time_hhmm が HH:MM の形式かを確認し、正しければ「毎日 」に続けて表示する", "引数": {"time_hhmm": "実行の予定（str）。24 時間制の HH:MM"}, "戻り値": "表示用の一行文字列（例: 毎日 09:30）", "エラー": {"TypeError": "time_hhmm が str でない", "ValueError": "time_hhmm が HH:MM の形式でない、または時が 0〜23、分が 0〜59 の範囲外"}, "副作用": "なし"}
def neo_schedule_label_text(time_hhmm: str) -> str:
    # 型を先に確認する
    if not isinstance(time_hhmm, str):
        raise TypeError("time_hhmm は str で指定してください")
    # ASCII の数字だけで HH:MM を照合する（時 00〜23、分 00〜59）
    if not re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", time_hhmm):
        raise ValueError("time_hhmm は 24 時間制の HH:MM である必要があります")
    return f"毎日 {time_hhmm}"
