# 判断: 歩数は 0 以上の int のみ受け付け、bool と int 以外は TypeError、負の値は ValueError にする。3 桁区切りの後に半角スペースを挟んで「歩」を付ける（例: 12000 は「12,000 歩」）。
# 歩数の純粋な表示関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。

# {"責務":"歩数を 3 桁区切りの「12,000 歩」の形の日本語の文字列にする","処理":["steps が bool でない int か確かめ、違えば TypeError にする","0 未満なら ValueError にする","format の桁区切り指定で 3 桁区切りにし、後ろに「 歩」を付ける"],"引数":{"steps":"歩数（0 以上の int）"},"戻り値":"3 桁区切りの歩数と「 歩」を連ねた文字列（例: 12,000 歩、0 歩）","副作用":"なし","エラー":{"TypeError":"int でない時（bool を含む）","ValueError":"負の値の時"}}
def steps_line(steps: int) -> str:
    # bool は int の一種だが、歩数としては不正なので除く
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise TypeError("steps は整数で指定してください")
    if steps < 0:
        raise ValueError("steps は 0 以上で指定してください")
    # 3 桁ごとにカンマを入れ、数字と「歩」の間に半角スペースを入れる
    return f"{steps:,} 歩"
