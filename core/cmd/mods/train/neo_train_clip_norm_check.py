# 判断: 純粋関数。副作用なし。
# {"責務": "勾配の切り取り値が 0.0 より大きく 10.0 以下かを確認する", "処理": "float 型（int と bool を除く）であることを確認し、0.0 より大きく 10.0 以下なら ok、範囲外なら problems に理由を入れて返す", "引数": {"clip_norm": "勾配の切り取り値。float。int は不可"}, "戻り値": {"ok": "範囲内なら true、範囲外なら false", "problems": "見つかった問題の文字列の配列。問題がなければ空配列"}, "エラー": {"TypeError": "clip_norm が float でない（int と bool を含む）"}}
def neo_train_clip_norm_check(clip_norm: float) -> dict:
    # 型を先に確認する（int は float として扱わない）
    if not isinstance(clip_norm, float):
        raise TypeError("clip_norm は float で指定してください")
    # NaN は比較が偽になるため、範囲外として problems に入る
    if 0.0 < clip_norm <= 10.0:
        return {"ok": True, "problems": []}
    return {
        "ok": False,
        "problems": [f"勾配の切り取り {clip_norm} は 0.0 より大きく 10.0 以下である必要があります"],
    }
