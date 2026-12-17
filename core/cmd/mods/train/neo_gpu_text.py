# Neo の GPU の使用率と VRAM の使用量から「GPU 40% ・ VRAM 2048MB」の 1 行の文字列を作る純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 使用率は 0〜100 の int のみ受け付け、範囲の外は ValueError にする
# 判断: VRAM の使用量は 0 以上の int のみ受け付け、負の値は ValueError にする（上限は仕様に無いので設けない）
# 判断: bool は int の一種だが数値として不正なので TypeError にする。float・str も TypeError にする

from __future__ import annotations

# 使用率の許される最小値と最大値（パーセント）
_UTIL_MIN = 0
_UTIL_MAX = 100


# {"責務":{"_check_int":"値が bool を除く int か確かめ、違えば TypeError にする"},
#  "処理":["bool なら TypeError にする","int でなければ TypeError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）"},
#  "補足":["範囲の確認は呼び出し側で行う"]}
def _check_int(name: str, value) -> None:
    # bool は int の一種だが、数値として意味が無いので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")


# {"責務":{"gpu_line":"GPU の使用率と VRAM の使用量を「GPU 40% ・ VRAM 2048MB」の 1 行の文字列にする"},
#  "処理":["util_percent が int か確かめ、違えば TypeError にする","util_percent が 0〜100 か確かめ、違えば ValueError にする","vram_mb が int か確かめ、違えば TypeError にする","vram_mb が 0 以上か確かめ、違えば ValueError にする","「GPU 使用率% ・ VRAM 使用量MB」の形に並べて返す"],
#  "引数":{"util_percent":"GPU の使用率（0〜100 の整数、パーセント）","vram_mb":"VRAM の使用量（0 以上の整数、MB）"},
#  "戻り値":"「GPU 40% ・ VRAM 2048MB」の形の 1 行の文字列",
#  "副作用":"なし",
#  "エラー":{"TypeError":"引数が int でない時（bool・float・str を含む）","ValueError":"util_percent が 0〜100 の外、または vram_mb が負の時"},
#  "補足":["区切りの「・」は前後に半角空白を 1 つずつ入れる"]}
def gpu_line(util_percent: int, vram_mb: int) -> str:
    # 使用率の型と範囲を確かめる
    _check_int("util_percent", util_percent)
    if util_percent < _UTIL_MIN or util_percent > _UTIL_MAX:
        raise ValueError("util_percent は 0 以上 100 以下で指定してください")

    # VRAM の型と範囲を確かめる
    _check_int("vram_mb", vram_mb)
    if vram_mb < 0:
        raise ValueError("vram_mb は 0 以上で指定してください")

    # 仕様の表記に並べて 1 行にする
    return "GPU " + str(util_percent) + "% ・ VRAM " + str(vram_mb) + "MB"
