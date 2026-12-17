# 判断: クロックは int（bool を含まない）のみ。100〜5000 MHz の範囲外は例外にせず ok False の problems で返し、text は空文字にする。

# 検査で受け付けるクロックの下限と上限（MHz。両端を含む）
# 理由: 想定する GPU の動作範囲に合わせ、極端な値は誤検出として弾く
CLOCK_MIN_MHZ = 100
CLOCK_MAX_MHZ = 5000


# {"責務": "GPU のクロック（MHz）を範囲で検査し、表示用の文字列を作る", "処理": "型を確認し、範囲外なら problems を付けて text を空文字にする。範囲内なら 3 桁区切りの「1,800 MHz」の形にする", "引数": {"mhz": "クロック（MHz）。int（bool は不可）"}, "戻り値": "ok、problems、text を持つ辞書。範囲外のとき text は空文字", "エラー": {"TypeError": "mhz が int でない（float や bool を含む）"}}
def gpu_clock_check(mhz: int) -> dict:
    # 型を先に確認する。小数の MHz は想定外の入力なので受け付けない
    # bool は int の派生のため、明示的に除外する
    if isinstance(mhz, bool) or not isinstance(mhz, int):
        raise TypeError("mhz は int で指定してください")
    # 範囲外は例外にせず problems で返す（一覧表示などで処理を止めないため）
    if mhz < CLOCK_MIN_MHZ or mhz > CLOCK_MAX_MHZ:
        message = f"クロックは {CLOCK_MIN_MHZ} 以上 {CLOCK_MAX_MHZ} 以下で指定してください"
        return {"ok": False, "problems": [message], "text": ""}
    # 千の位ごとにカンマを入れる（Python の書式指定で桁区切りを付ける）
    # 例: 1800 は「1,800 MHz」になり、読みやすさを上げる
    text = f"{mhz:,} MHz"
    return {"ok": True, "problems": [], "text": text}
