# 判断: 純粋関数。副作用なし。


# {"責務": "実行先の指定を表示用の名前にする", "処理": "cpu・cuda・auto をそれぞれ「CPU」「GPU」「自動選択」に変換する", "引数": {"device": "実行先の文字列。cpu・cuda・auto のいずれか（完全一致）"}, "戻り値": "表示用の名前の文字列", "エラー": {"TypeError": "device が str でない", "ValueError": "device が cpu・cuda・auto のいずれでもない"}}
def device_choice_label(device: str) -> str:
    # 型を先に確認する
    if not isinstance(device, str):
        raise TypeError("device は str で指定してください")
    # 指定の対応表（表に無い値は範囲外として扱う）
    labels = {"cpu": "CPU", "cuda": "GPU", "auto": "自動選択"}
    if device not in labels:
        raise ValueError("device は cpu・cuda・auto のいずれかである必要があります")
    return labels[device]
