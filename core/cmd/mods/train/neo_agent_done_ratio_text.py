# 判断: 純粋関数。副作用なし。
# {"責務":"完了した手順と全体の手順から完了率を求め、「完了 N%」の文字列にする","処理":"型と範囲を検査し、整数の百分率を四捨五入（半分は切り上げ）で求めて表示する","引数":{"done":"完了した手順（int、0 以上）","total":"全体の手順（int、1 以上）"},"戻り値":"「完了 N%」の str","エラー":{"TypeError":"done または total が int でない（bool を含む）","ValueError":"done が負、total が 1 未満、または done が total を超える"}}


# {"責務":"整数かどうかを判定する（bool は int として扱わない）","処理":"int 型で、かつ bool でないかを返す","引数":{"value":"判定する値"},"戻り値":"int（bool 以外）なら True","エラー":"なし"}
def _is_plain_int(value):
    # bool は int の一種だが、手順の数としては拒否する
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":"完了した手順と全体の手順から完了率を求め、「完了 N%」の文字列にする","処理":"型と範囲を検査し、整数演算で百分率を四捨五入して表示する","引数":{"done":"完了した手順（int）","total":"全体の手順（int）"},"戻り値":"str","エラー":{"TypeError":"int でない","ValueError":"範囲外"}}
def neo_agent_done_ratio_text(done, total):
    # 型が違えば TypeError にする
    if not _is_plain_int(done) or not _is_plain_int(total):
        raise TypeError("done と total は int である必要があります")
    # 全体は 1 以上、完了は 0 以上で、完了は全体を超えてはいけない
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if done < 0:
        raise ValueError("done は 0 以上である必要があります")
    if done > total:
        raise ValueError("done は total を超えてはいけません")
    # 百分率の四捨五入を整数演算で行う（半分は切り上げ）
    percent = (done * 200 + total) // (2 * total)
    return "完了 {}%".format(percent)
