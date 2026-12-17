# 判断: 無応答の秒数は有限で 0 以上に限り、負・NaN・無限大は ValueError にする
# 判断: 移行の秒数は有限で 0 より大きい値に限り、0 以下・NaN・無限大は ValueError にする
# 判断: bool・文字列など数値でない値は TypeError にし、bool は数値とみなさない
# 判断: 無応答の秒数が移行の秒数と同じ時は移行する（以上で判定する）
# Neo が無応答の状態から省電力の移行モードへ入るかを判定する純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
import math


# {"責務":{"_check_seconds":"秒数の引数の型と値を確かめ、有限の float にして返す"},
#  "処理":["bool を含めて int か float か確かめ、違えば TypeError にする","float に変換し、大きすぎて変換できない時は ValueError にする","有限でなければ ValueError にする","exclusive が False なら minimum 未満を、True なら minimum 以下を ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる秒数","minimum":"許される最小値","exclusive":"True なら minimum を含まない（0 より大きい必要がある）"},
#  "戻り値":"確かめた秒数（float）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int・float でない（bool を含む）時","ValueError":"value が有限でない、変換できない、または minimum の条件を満たさない時"},
#  "補足":["should_idle の両方の引数の確認に使う"]}
def _check_seconds(name: str, value, minimum: float, exclusive: bool) -> float:
    # bool は int の一種だが、秒数としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(name + " は数値で指定してください")
    try:
        seconds = float(value)
    except OverflowError as exc:
        # 大きすぎる int は float にできないので、有限でない値として扱う
        raise ValueError(name + " は有限の値で指定してください") from exc
    if not math.isfinite(seconds):
        raise ValueError(name + " は有限の値で指定してください")
    if exclusive:
        if seconds <= minimum:
            raise ValueError(name + " は " + str(minimum) + " より大きい値で指定してください")
    elif seconds < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")
    return seconds


# {"責務":{"should_idle":"無応答の秒数が移行の秒数以上かを判定し、移行するかどうかを返す"},
#  "処理":["idle_seconds を有限で 0 以上か確かめ、違えば TypeError か ValueError にする","threshold_seconds を有限で 0 より大きいか確かめ、違えば TypeError か ValueError にする","idle_seconds が threshold_seconds 以上なら True、未満なら False を返す"],
#  "引数":{"idle_seconds":"無応答の秒数（有限で 0 以上の int か float）","threshold_seconds":"移行の秒数（有限で 0 より大きい int か float）"},
#  "戻り値":"無応答の秒数が移行の秒数以上なら True、未満なら False",
#  "副作用":"なし",
#  "エラー":{"TypeError":"どちらかの引数が int・float でない（bool を含む）時","ValueError":"idle_seconds が負・NaN・無限大の時、または threshold_seconds が 0 以下・NaN・無限大の時"},
#  "補足":["判定は純粋な比較だけで、時刻の取得や状態の保存はしない"]}
def should_idle(idle_seconds: float, threshold_seconds: float) -> bool:
    idle = _check_seconds("idle_seconds", idle_seconds, 0.0, False)
    threshold = _check_seconds("threshold_seconds", threshold_seconds, 0.0, True)

    # 無応答の秒数が移行の秒数以上なら移行する
    return idle >= threshold
