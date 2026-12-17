# 機器の数値（VRAM・RAM・GPU の有無）を日本語の 1 行の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 数値は int と float を受け付けて float にし、bool や文字列は TypeError、負の値と nan・inf は ValueError にする。表示は小数 1 桁（例: 16.0GB）

import math


# {"責務":{"_check_size":"GB の値を確かめて float にする"},
#  "処理":["bool を除いた int か float か確かめ、違えば TypeError にする","有限かつ 0 以上か確かめ、違えば ValueError にする","float にして返す"],
#  "引数":{"name":"エラー文に出す項目名","value":"確かめる GB の値"},
#  "戻り値":"float にした GB の値",
#  "副作用":"なし",
#  "エラー":{"TypeError":"値が数値でない時（bool を含む）","ValueError":"負の値、または nan・inf の時"},
#  "補足":["vram_gb と ram_gb の確認に使う"]}
def _check_size(name: str, value) -> float:
    # bool は int の一種だが、GB の値としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(name + " は数値で指定してください")
    # nan・inf は大小比較の意味が無いので先に除く
    if not math.isfinite(value):
        raise ValueError(name + " は有限の数で指定してください")
    if value < 0:
        raise ValueError(name + " は 0 以上で指定してください")
    return float(value)


# {"責務":{"machine_line":"機器の VRAM・RAM・GPU の有無を「VRAM 16.0GB・RAM 32.0GB・GPU あり」の 1 行にする"},
#  "処理":["vram_gb と ram_gb の値を確かめる","has_gpu が bool か確かめる","GPU ありなら「GPU あり」、なしなら「GPU なし」を選ぶ","小数 1 桁の GB 表記で 1 行に並べる"],
#  "引数":{"vram_gb":"GPU のメモリ量（GB、0 以上の数）","ram_gb":"システムのメモリ量（GB、0 以上の数）","has_gpu":"GPU の有無（bool）"},
#  "戻り値":"日本語の 1 行の文字列（例: VRAM 16.0GB・RAM 32.0GB・GPU あり）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"数値でない値、または has_gpu が bool でない時","ValueError":"負の値、または nan・inf の時"},
#  "補足":["GPU なしの時も VRAM の値は先頭に出す（0 を渡せば VRAM 0.0GB と出る）"]}
def machine_line(vram_gb: float, ram_gb: float, has_gpu: bool) -> str:
    # 3 つの値を先に全て確かめる（途中で不正なら何も返さない）
    vram = _check_size("vram_gb", vram_gb)
    ram = _check_size("ram_gb", ram_gb)
    if not isinstance(has_gpu, bool):
        raise TypeError("has_gpu は bool で指定してください")
    # GPU の有無で末尾の表記を選ぶ
    gpu_text = "GPU あり" if has_gpu else "GPU なし"
    return "VRAM " + f"{vram:.1f}" + "GB・RAM " + f"{ram:.1f}" + "GB・" + gpu_text
