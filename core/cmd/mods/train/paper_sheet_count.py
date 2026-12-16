# 紙の枚数換算（U4716）。紙一枚の重さと全体の重さから枚数を求める純粋関数のモジュール。
# 外部への通信・ファイル書き込み・GPU は使わない。
# 判断（設計書に無い値）: 重さの単位はグラムに固定し、枚数は端数を切り捨てた整数で返す（不足を出さないため）。
# {"責務":{"module":"紙一枚の重さと全体の重さから枚数を切り捨てで求める"},
#  "処理":["_check_positive: 数値で 0 より大きいかを確かめる","paper_sheet_count: 全体の重さを一枚の重さで割り、切り捨てる"],
#  "補足":"重さは同じ単位（グラム）で渡す。浮動小数の誤差を避けるため、整数に近い商は丸めてから切り捨てる。"}
import math


# {"責務":{"_check_positive":"値が 0 より大きい有限の数値かを確かめ、違えば拒否する"},
#  "処理":["bool を除外し、int か float かを確かめる","nan・無限大・0 以下を拒否する"],
#  "引数":{"name":"エラー表示に使う項目名","value":"確かめる値"},
#  "戻り値":{"なし":"値が正しければ何もしない"},
#  "エラー":"数値でない、0 以下、または有限でない時は ValueError"}
def _check_positive(name, value):
    # bool は int の一種だが、重さとしては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} は 0 より大きい値にしてください")


# {"責務":{"paper_sheet_count":"紙一枚の重さと全体の重さから、枚数を切り捨てで求める"},
#  "処理":["両方の重さが 0 より大きい数値か確かめる","全体の重さを一枚の重さで割る","浮動小数の誤差で整数の商が一つ減るのを防ぐため、小数第六位で丸めてから切り捨てる"],
#  "引数":{"sheet_g":"紙一枚の重さ（グラム）","total_g":"紙全体の重さ（グラム）"},
#  "戻り値":{"枚数":"切り捨てた枚数（整数）"},
#  "エラー":"どちらかが数値でない、0 以下、または有限でない時は ValueError"}
def paper_sheet_count(sheet_g, total_g):
    _check_positive("紙一枚の重さ", sheet_g)
    _check_positive("全体の重さ", total_g)

    # 割り算の結果を小数第六位で丸めてから切り捨てる（例: 0.3 / 0.1 が 2.999… になるのを防ぐ）
    ratio = round(total_g / sheet_g, 6)
    return math.floor(ratio)
