# 判断: 符号は 4 種の完全一致のみ受け付け（大文字小文字は区別し、前後の空白も許さない）。未知の符号・空文字は ValueError、str 以外は TypeError にする。
# 手法の符号を表示用の「[TAH] 適応型ハイブリッド」の形の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。

# 符号ごとの表示文字列
METHOD_TAG_TEXT = {
    "tah": "[TAH] 適応型ハイブリッド",
    "gru": "[GRU] 門付き再帰",
    "ssm": "[SSM] 状態空間",
    "transformer": "[TF] 注意機構",
}


# {"責務":"手法の符号を表示用の手法名の文字列にする","処理":["code が str か確かめ、違えば TypeError にする","code が 4 種の符号のどれかか確かめ、違えば ValueError にする","符号に対応する表示文字列を返す"],"引数":{"code":"手法の符号（tah・gru・ssm・transformer のいずれか）"},"戻り値":"表示用の文字列（例: [TAH] 適応型ハイブリッド）","副作用":"なし","エラー":{"TypeError":"code が str でない時","ValueError":"未知の符号、または空文字の時"}}
def method_tag(code: str) -> str:
    # 型を確かめる
    if not isinstance(code, str):
        raise TypeError("code は str で指定してください")
    # 登録された符号だけを受け付け、対応する表示文字列を返す
    if code not in METHOD_TAG_TEXT:
        raise ValueError("code は tah・gru・ssm・transformer のいずれかで指定してください")
    return METHOD_TAG_TEXT[code]
