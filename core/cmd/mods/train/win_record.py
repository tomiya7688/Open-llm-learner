# 対局・試合の勝敗の集計（U3601）。"win" "loss" "draw" の列から、件数・勝率・最長連勝を求める純粋な関数。
# ファイルや外部には触れず、標準ライブラリだけを使う。不正な語は ValueError で止める。
from decimal import Decimal, ROUND_HALF_UP

# 受け付ける語。これ以外は ValueError にする。
_RESULTS = ("win", "loss", "draw")


# {"責務":"勝率を小数第1位（四捨五入）の％の数にする。分母が 0 なら None を返す",
#  "処理":["分母が 0 なら None を返す","勝ち数を 100 倍して分母で割り、小数第1位を四捨五入する"],
#  "引数":{"wins":"勝ち数","games":"分母にする勝ち数と負け数の合計"},
#  "戻り値":{"float|None":"小数第1位までの勝率（％）、分母が 0 なら None"},
#  "エラー":{},
#  "補足":"引き分けは分母に含めない。呼び出し側が games を決める"}
def _rate_percent(wins, games):
    if games == 0:
        return None
    value = Decimal(wins) * 100 / Decimal(games)
    return float(value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


# {"責務":"勝敗の列を集計し、件数・勝ち・負け・引き分け・勝率・最長連勝を返す",
#  "処理":["各語が win・loss・draw のどれかを確かめる（それ以外は ValueError）","語ごとに件数を数え、連勝の長さを更新する","引き分けは連勝を途切れさせる","勝率を勝ち数÷（勝ち数＋負け数）で求める"],
#  "引数":{"results":"\"win\" \"loss\" \"draw\" の文字列の列（list か tuple）"},
#  "戻り値":{"dict":"games（件数）、wins、losses、draws、win_rate（％・小数第1位、対象がなければ None）、longest_win_streak（最長連勝）"},
#  "エラー":{"ValueError":"列でない、または知らない語が含まれる場合"},
#  "副作用":{}}
def tally(results):
    if not isinstance(results, (list, tuple)):
        raise ValueError("勝敗は list か tuple で指定してください")
    counts = {"win": 0, "loss": 0, "draw": 0}
    longest = 0
    streak = 0
    for i, r in enumerate(results):
        if not isinstance(r, str) or r not in _RESULTS:
            raise ValueError(f"{i} 番目の勝敗 {r!r} は win・loss・draw のどれかで指定してください")
        counts[r] += 1
        # 勝ちの時だけ連勝を伸ばし、負けと引き分けは連勝を途切れさせる
        if r == "win":
            streak += 1
            longest = max(longest, streak)
        else:
            streak = 0
    decided = counts["win"] + counts["loss"]
    return {
        "games": len(results),
        "wins": counts["win"],
        "losses": counts["loss"],
        "draws": counts["draw"],
        "win_rate": _rate_percent(counts["win"], decided),
        "longest_win_streak": longest,
    }
