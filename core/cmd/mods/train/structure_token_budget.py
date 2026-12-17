#!/usr/bin/env python3
# 推定トークン数が上限に収まるかを確かめる純粋な関数（学習の長さの上限の確認）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 推定トークン数は文字数を 2 で割って切り上げた値とする（文字数 ÷ 2 の切り上げ）
# 判断: 上限と推定値が等しい場合は収まると判定する（以下の判定）

# {"責務":{"structure_token_budget":"文字列の推定トークン数が上限以下かを判定する"},
#  "処理":["文字列か確かめる","上限が整数か確かめる","空の文字列と 1 未満の上限をエラーにする","文字数を 2 で割って切り上げ、推定トークン数とする","推定トークン数が上限以下かを返す"],
#  "引数":{"text":"判定する文字列","limit":"推定トークン数の上限（1 以上の整数）"},
#  "戻り値":{"fits":"上限以下なら True、超えるなら False","estimated_tokens":"推定トークン数"},
#  "エラー":{"TypeError":"text が文字列でない、または limit が整数でないとき","ValueError":"text が空の文字列のとき、または limit が 1 未満のとき"},
#  "補足":["bool は整数として扱わない"]}
def structure_token_budget(text, limit):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は整数で指定してください")
    if text == "":
        raise ValueError("text は空の文字列にできません")
    if limit < 1:
        raise ValueError("limit は 1 以上で指定してください")

    # 文字数を 2 で割って切り上げる（整数の演算で切り上げる）
    estimated = (len(text) + 1) // 2
    return {"fits": estimated <= limit, "estimated_tokens": estimated}
