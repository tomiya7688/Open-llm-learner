# 判断: 生成ステップ数は 1〜150 の範囲のみ受け付ける。範囲外は仕様どおり ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "画像の生成ステップ数を表示用の文字列にする", "処理": "steps が 1〜150 の int なら「N ステップ」の形で返し、範囲外は ValueError を投げる", "引数": {"steps": "生成ステップ数。1〜150 の int"}, "戻り値": "「N ステップ」の形の文字列", "エラー": {"TypeError": "steps が int でない（bool を含む）", "ValueError": "steps が 1 未満または 150 を超える"}}
def neo_image_steps_label(steps: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise TypeError("steps は int で指定してください")
    # 範囲を確認する
    if steps < 1 or steps > 150:
        raise ValueError("steps は 1〜150 である必要があります")
    return f"{steps} ステップ"
