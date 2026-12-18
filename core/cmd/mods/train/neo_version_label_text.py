# 判断: 段階名は前後の空白を除いた結果が空なら空とみなす。bool は整数として扱わない。版は 1 以上の整数のみとする。


# {"責務": "版と段階から版ラベルを日本語の一行にする", "処理": "版が 1 以上の int、段階が空でない str であることを確かめ、「v版 段階」の形で返す", "引数": {"version": "版番号。1 以上の int", "stage": "段階名。空でない str（例: 試験）"}, "戻り値": "表示用の一行文字列（例: v3 試験）", "エラー": {"TypeError": "version が int でない（bool を含む）、または stage が str でない", "ValueError": "version が 1 未満、または stage が空または空白のみ"}}
def neo_version_label_text(version: int, stage: str) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(version, bool) or not isinstance(version, int):
        raise TypeError("version は int で指定してください")
    if not isinstance(stage, str):
        raise TypeError("stage は str で指定してください")
    # 値の範囲を確認する
    if version < 1:
        raise ValueError("version は 1 以上である必要があります")
    if stage.strip() == "":
        raise ValueError("stage は空でない必要があります")
    return f"v{version} {stage}"
