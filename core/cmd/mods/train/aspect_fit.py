#!/usr/bin/env python3
# 写真を縦横比を保って縮めるための純粋な計算。外部接続・ファイル入出力は行わない。
# {"責務":{"aspect_fit":"元の幅と高さと上限の幅から、縦横比を保った整数の幅と高さを求める"},
#  "処理":["入力の型と正の値を検査する","上限以下なら元の大きさを返す","上限より大きければ幅を上限にし、高さを比例計算して四捨五入する"],
#  "引数":[],"戻り値":[],"副作用":{}}


# {"責務":{"_check_positive_int":"引数が正の整数であることを検査する"},"処理":["bool を除外して int か確かめる","0 以下を拒否する"],"引数":{"name":"エラー表示に使う引数名","value":"検査する値"},"戻り値":{"なし":"検査に通れば何も返さない"},"エラー":{"ValueError":"整数でない、または 1 未満の時"},"補足":["bool は int の一種だが、大きさとして扱わないため拒否する"]}
def _check_positive_int(name, value):
    # bool は int の部分型なので、真偽値を大きさとして受け付けないよう先に除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < 1:
        raise ValueError(f"{name} は 1 以上で指定してください")


# {"責務":{"fit_size":"縦横比を保って、上限の幅に収まる幅と高さを整数で求める"},"処理":["元の幅・高さ・上限の幅を検査する","元の幅が上限以下なら元の大きさを返す","幅を上限に合わせ、高さを比例計算して四捨五入する","高さは 1 未満にならないよう 1 以上にする"],"引数":{"width":"元の幅（正の整数）","height":"元の高さ（正の整数）","max_width":"上限の幅（正の整数）"},"戻り値":{"width":"縮めた後の幅（整数）","height":"縮めた後の高さ（整数）"},"副作用":{},"エラー":{"ValueError":"いずれかが整数でない、または 1 未満の時"},"補足":["四捨五入は半分を切り上げる（整数演算で行う）","上限以下の時は拡大しない"]}
def fit_size(width, height, max_width):
    # 入力が正の整数かを先に確かめる
    _check_positive_int("width", width)
    _check_positive_int("height", height)
    _check_positive_int("max_width", max_width)
    # 上限以下なら縮める必要がないので元の大きさを返す
    if width <= max_width:
        return width, height
    # 高さの比例計算を整数で行い、半分を切り上げて四捨五入する
    new_height = (height * max_width * 2 + width) // (2 * width)
    # 極端な縦長でも高さが 0 にならないよう 1 以上にする
    if new_height < 1:
        new_height = 1
    return max_width, new_height
