# 判断: 純粋関数。副作用なし。

# {"責務":"時間帯の開始と終了を「HH:00〜HH:00」の表示文字列にする","処理":"各値を 0〜23 の範囲で検査し、2 桁ゼロ埋めの時と分の 00 をつないで文字列にする","引数":"start: 開始の時（int 0〜23）、end: 終了の時（int 0〜23）","戻り値":"「HH:00〜HH:00」の形の str","エラー":"型が違えば TypeError、範囲外は ValueError","副作用":"なし"}
def neo_window_label_text_u9093(start, end):
    # 各引数の型と範囲を先に検査する
    _require_hour(start, "start")
    _require_hour(end, "end")
    return f"{start:02d}:00〜{end:02d}:00"


def _require_hour(value, name):
    # bool は int として扱わず TypeError にする
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")
    if not 0 <= value <= 23:
        raise ValueError(f"{name} は 0〜23 の範囲で指定してください")
