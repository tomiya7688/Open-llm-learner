# 判断: 秒数は 0 以上の int のみ受け付ける。0 以外は 0 でない単位だけを「時間・分・秒」の順に並べ、例えば 3600 秒は「1 時間」、3720 秒は「1 時間 2 分」とする。0 秒は「0 秒」。bool・float は TypeError、負数は ValueError とする。
import math


# 内部: 秒数の型と範囲を確認する（bool は整数として扱わない）
def _check_seconds(seconds) -> None:
    # 型は int のみ許可し、bool と float は拒否する
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 経過時間は負にならないので 0 以上だけを受け付ける
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")


# 内部: 秒数を時間・分・秒に分ける（1 時間は 3600 秒、1 分は 60 秒）
def _split_seconds(seconds: int) -> tuple:
    # 時間は 3600 で割った商、残りを 60 で割って分と秒を求める
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return hours, minutes, secs


# 内部: 0 でない単位だけを日本語の語にする
def _unit_parts(hours: int, minutes: int, secs: int) -> list:
    # 値が 0 の単位は表示しないので、空のリストになることもある
    parts = []
    if hours > 0:
        parts.append(f"{hours} 時間")
    if minutes > 0:
        parts.append(f"{minutes} 分")
    if secs > 0:
        parts.append(f"{secs} 秒")
    return parts


# {"責務": "秒数を「1 時間 2 分」「45 秒」「3 分」の形の日本語表示にする", "処理": "型と範囲を検査し、時間・分・秒に分けて 0 でない単位だけを空白で連結する。全て 0 なら「0 秒」", "引数": {"seconds": "経過秒数。0 以上の int（bool 不可）"}, "戻り値": "日本語の表示文字列", "エラー": {"TypeError": "seconds が int でない、または bool である", "ValueError": "seconds が負である"}}
def duration_text(seconds: int) -> str:
    # 型と範囲を先に確認する
    _check_seconds(seconds)
    # 時間・分・秒に分けて、0 でない単位だけを並べる
    hours, minutes, secs = _split_seconds(seconds)
    parts = _unit_parts(hours, minutes, secs)
    # 全て 0 の時は「0 秒」と表示する（空文字にしない）
    if not parts:
        return "0 秒"
    return " ".join(parts)
