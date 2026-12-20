"""秒数を日本語の期間表記（例: 「1日2時間3分4秒」）に変換する純粋関数を提供するモジュール。

画面・学習本体からは呼び出さず、単体で検査できる変換だけを持つ。
標準ライブラリのみに依存する。
"""

import math


# format_duration_ja
# {"責務": "秒数を「1日2時間3分4秒」の形式の日本語の期間表記に変換する。", "処理": "小数を切り捨てて整数秒にし、日・時間・分・秒の単位へ順に割り振る。値が 0 の単位は省き、全て 0 の時は「0秒」を返す。", "引数": "seconds は 0 以上で有限な int または float。", "戻り値": "日本語の期間表記の str。", "エラー": "bool・文字列などの非数値は TypeError。負数・NaN・無限大は ValueError。", "補足": "bool は int の部分型だが、期間の入力としては不正なので TypeError にする。副作用はなく、引数は変更しない。"}
def format_duration_ja(seconds: int | float) -> str:
    # bool は int の部分型なので、先に明示的に除外する。
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds は int または float である必要があります。")

    # NaN・無限大は期間として意味を持たないので除外する。
    if isinstance(seconds, float) and not math.isfinite(seconds):
        raise ValueError("seconds は有限な値である必要があります。")

    # 負の秒数は表記の対象外とする。
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります。")

    # 小数は切り捨てて整数秒として扱う（値は非負なので int() は切り捨てと同じ）。
    total = int(seconds)

    # 日・時間・分・秒へ順に割り振る。
    days, rest = divmod(total, 86400)
    hours, rest = divmod(rest, 3600)
    minutes, secs = divmod(rest, 60)

    # 値が 0 でない単位だけを、大きい単位から順に連結する。
    parts = []
    for value, unit in ((days, "日"), (hours, "時間"), (minutes, "分"), (secs, "秒")):
        if value:
            parts.append(f"{value}{unit}")

    # 全ての単位が 0 の時は「0秒」とする。
    if not parts:
        return "0秒"
    return "".join(parts)
