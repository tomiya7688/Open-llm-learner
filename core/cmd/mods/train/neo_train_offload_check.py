# 判断: 純粋関数。副作用なし。
# 退避の方式（none・cpu・disk）が定義の中にあるかを検査する（U9412）。
# 外部への通信・ファイルの読み書き・時刻の取得は行わない。

_MODES = ("none", "cpu", "disk")


# {"責務":"退避の方式が none・cpu・disk のいずれかかを検査する","処理":["方式が str かを確かめる","定義の中になければ problems に入れる"],"引数":{"mode":"退避の方式（str）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"mode が str でない時は TypeError"}
def neo_train_offload_check(mode):
    # 文字列以外は検査の対象外として拒否する
    if not isinstance(mode, str):
        raise TypeError("退避の方式は str で指定してください")
    problems = []
    # 定義にない値は問題として記録する
    if mode not in _MODES:
        problems.append("退避の方式は none・cpu・disk のいずれかにしてください")
    return {"ok": not problems, "problems": problems}
