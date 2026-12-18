# 判断: 純粋関数。副作用なし。
# 画面の配色が light・dark・system のいずれかかを確かめ、外れていれば問題の文言を返す（U9216）。外部への通信・保存は行わない。
# {"責務":"画面の配色が light・dark・system のいずれかかを確かめる","処理":"配色の型を検査し、3つのいずれかに完全一致すれば ok、それ以外は「配色が light・dark・system 以外」を problems に入れる","引数":"value は画面の配色（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"value が str でない時は TypeError"}
def neo_chat_theme_check(value: str) -> dict:
    # 型を先に確認する
    if not isinstance(value, str):
        raise TypeError("value は str で指定してください")
    # 許可された3つの値に完全一致するかを見る（大文字小文字は区別する）
    if value in ("light", "dark", "system"):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["配色が light・dark・system 以外"]}
