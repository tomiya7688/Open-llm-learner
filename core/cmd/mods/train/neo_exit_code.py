# 結果の辞書（"ok": bool を持つ）から終了の符号を決める純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: dict でなければ TypeError、"ok" が無い・bool でない場合は ValueError にし、ok が True なら 0、False なら 1 を返す（"ok" 以外の鍵は無視する）

# {"責務":{"exit_code":"結果の辞書の ok から終了の符号（成功 0、失敗 1）を決める"},
#  "処理":["result が dict か確かめ、違えば TypeError にする","\"ok\" の鍵が無ければ ValueError にする","ok の値が bool か確かめ、違えば ValueError にする","True なら 0、False なら 1 を返す"],
#  "引数":{"result":"結果の辞書。\"ok\" の鍵に bool を持つ"},
#  "戻り値":"終了の符号（0 または 1）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"result が dict でない時","ValueError":"\"ok\" の鍵が無い時、または ok が bool でない時"},
#  "補足":["ok 以外の鍵は読まない"]}
def exit_code(result: dict) -> int:
    # 辞書でなければ鍵を調べられない
    if not isinstance(result, dict):
        raise TypeError("result は dict で指定してください")
    if "ok" not in result:
        raise ValueError('result に "ok" の鍵がありません')
    ok = result["ok"]
    # 成功か失敗かを bool で表せない値は判断できないので拒否する
    if not isinstance(ok, bool):
        raise ValueError('"ok" の値は bool で指定してください')
    # 成功は 0、失敗は 1
    if ok:
        return 0
    return 1
