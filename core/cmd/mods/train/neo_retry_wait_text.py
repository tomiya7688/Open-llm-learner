# 判断: 純粋関数。副作用なし。
# {"責務":"再試行までの待ち秒を表示文にする","処理":"bool と非 int を TypeError、負数を ValueError で弾き、「N 秒後に再試行」を作る","引数":{"seconds":"待ち秒（int 0 以上。bool は不可）"},"戻り値":"「N 秒後に再試行」の形の文字列","エラー":{"TypeError":"seconds が int 以外、または bool","ValueError":"seconds が 0 未満"}}
def neo_retry_wait_text(seconds: int) -> str:
    # bool は int のサブクラスなので、整数判定より前に明示的に弾く
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("待ち秒は整数で指定してください")
    # 待ち時間は 0 秒以上。負の待ち時間は表示として意味を持たない
    if seconds < 0:
        raise ValueError("待ち秒は 0 以上である必要があります")
    # 0 秒を含め、常に「N 秒後に再試行」の形で返す
    return f"{seconds} 秒後に再試行"
