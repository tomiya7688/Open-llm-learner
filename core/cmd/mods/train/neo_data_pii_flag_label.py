# 判断: 純粋関数。副作用なし。


# {"責務":"個人情報の疑いの有無を表示用の文字列にする","処理":"bool 型を確認し、True なら「疑いあり」、False なら「疑いなし」を返す","引数":{"flag":"個人情報の疑い（bool）"},"戻り値":"表示用の文字列（str、疑いあり・疑いなし のいずれか）","エラー":{"TypeError":"flag が bool でない"}}
def neo_data_pii_flag_label(flag: bool) -> str:
    # bool 以外（int の 1 や 0 を含む）は仕様どおり拒否する
    if not isinstance(flag, bool):
        raise TypeError("flag は bool で指定してください")
    # True は疑いあり、False は疑いなし
    if flag:
        return "疑いあり"
    return "疑いなし"
