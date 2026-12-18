# 判断: 純粋関数。副作用なし。
# ダウンロードの進み具合を「NN.N%（N.N MB / N.N MB）」の文字にする（U9123）。
# 受信済みと全体の大きさは 1024 倍基準の MB で表す。

_MB = 1024 * 1024


# {"責務":"受信済みと全体の大きさから進み具合の文字を作る","処理":["両方が int かを確かめる","受信済みが 0 以上、全体が 1 以上かを確かめる","受信が全体を超えていないかを確かめる","割合と MB を小数 1 桁にして並べる"],"引数":{"received":"受信済みの大きさ（int、0 以上、バイト）","total":"全体の大きさ（int、1 以上、バイト）"},"戻り値":"例 50.0%（1.0 MB / 2.0 MB）の文字列（str）","エラー":"int でない時は TypeError。範囲外や受信が全体を超える時は ValueError"}
def neo_download_progress_text_u9123(received, total):
    # bool は int として扱わず、型違いとして拒否する
    if isinstance(received, bool) or not isinstance(received, int):
        raise TypeError("受信済みの大きさは int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("全体の大きさは int で指定してください")
    if received < 0:
        raise ValueError("受信済みの大きさは 0 以上にしてください")
    if total < 1:
        raise ValueError("全体の大きさは 1 以上にしてください")
    if received > total:
        raise ValueError("受信が全体の大きさを超えています")
    percent = received * 100 / total
    return f"{percent:.1f}%（{received / _MB:.1f} MB / {total / _MB:.1f} MB）"
