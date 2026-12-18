# 判断: 純粋関数。副作用なし。
# 退避の方式（none・cpu・disk）を表示名に変える（U9411）。
# 外部への通信・ファイルの読み書き・時刻の取得は行わない。

_LABELS = {
    "none": "退避なし",
    "cpu": "CPU へ退避",
    "disk": "ディスクへ退避",
}


# {"責務":"退避の方式を表示名に変える","処理":["方式が str かを確かめる","none・cpu・disk の表示名を返す","それ以外の値は ValueError にする"],"引数":{"mode":"退避の方式（str: none・cpu・disk）"},"戻り値":"表示名の文字列","エラー":{"TypeError":"mode が str でない","ValueError":"mode が none・cpu・disk のどれでもない"}}
def neo_train_offload_label(mode):
    # 型を先に確かめる（文字列以外は受け付けない）
    if not isinstance(mode, str):
        raise TypeError("退避の方式は str で指定してください")
    # 定義にない値は表示名を作れないので拒否する
    if mode not in _LABELS:
        raise ValueError("退避の方式は none・cpu・disk のいずれかにしてください")
    return _LABELS[mode]
