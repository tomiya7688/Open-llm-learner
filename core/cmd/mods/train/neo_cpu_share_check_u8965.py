# 判断: 純粋関数。副作用なし。


# {"責務": "CPU の使用率の上限が範囲内かを判定する", "処理": "share が 0.1 以上 1.0 以下なら ok、範囲外なら問題を 1 件入れて返す。NaN は比較が偽になるため範囲外になる", "引数": {"share": "CPU の使用率の上限。数値（float、int も可）"}, "戻り値": "{ok: bool, problems: 文字列のリスト} の辞書", "エラー": {"TypeError": "share が数値でない（bool を含む）"}}
def cpu_share_check_u8965(share: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(share, bool) or not isinstance(share, (int, float)):
        raise TypeError("share は数値で指定してください")
    # 0.1 以上 1.0 以下なら範囲内とする（範囲外は problems で返す）
    if 0.1 <= share <= 1.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["CPU 使用率の上限が範囲外"]}
