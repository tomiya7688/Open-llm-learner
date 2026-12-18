# 判断: 純粋関数。副作用なし。
# top_k は 0 以上の int とする。0 は「無効」を表すので ok とする。bool は int として扱わない。


# {"責務": "top_k が 0 以上かを確かめる", "処理": "top_k が 0 以上なら ok（0 は無効の意味で ok）、負なら problems に「top_k が範囲外」を入れて返す", "引数": {"top_k": "上位候補の数（int）。0 は無効"}, "戻り値": "ok（bool）と problems（list[str]）を持つ辞書", "エラー": {"TypeError": "top_k が int でない、または bool"}}
def neo_top_k_check_u8988(top_k: int) -> dict:
    # 型を先に確認する（bool は int の一種だが数値として扱わない）
    if isinstance(top_k, bool) or not isinstance(top_k, int):
        raise TypeError("top_k は int で指定してください")
    # 0 は「無効」として ok。負の値だけを範囲外とする
    if top_k >= 0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["top_k が範囲外"]}
