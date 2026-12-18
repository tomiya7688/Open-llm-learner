# 判断: 純粋関数。副作用なし。
# 途中まで受信した保存を、続きから再開できるかを確かめる（U9125）。
# 受信済みが全体より少なければ再開できる。全部受信済みなら再開する必要が無い。

_MAX_MESSAGE = "既に全部受信済み"


# {"責務":"途中まで受信した大きさから、続きから再開できるかを確かめる","処理":["両方が int かを確かめる","受信済みが 0 以上、全体が 1 以上かを確かめる","受信済みが全体より少なければ ok にする","以上なら「既に全部受信済み」を入れる"],"引数":{"received":"受信済みの大きさ（int、0 以上）","total":"全体の大きさ（int、1 以上）"},"戻り値":"{ok: 再開できれば true, problems: 問題の文言の一覧}","エラー":"int でない時は TypeError。範囲外の値は ValueError"}
def neo_download_resume_check(received, total):
    # bool は int として扱わず、型違いとして拒否する
    if isinstance(received, bool) or not isinstance(received, int):
        raise TypeError("受信済みの大きさは int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("全体の大きさは int で指定してください")
    if received < 0:
        raise ValueError("受信済みの大きさは 0 以上にしてください")
    if total < 1:
        raise ValueError("全体の大きさは 1 以上にしてください")
    # 全体に届いていなければ、続きから受信できる
    if received < total:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": [_MAX_MESSAGE]}
