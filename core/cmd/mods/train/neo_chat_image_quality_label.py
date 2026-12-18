# 判断: 純粋関数。副作用なし。


# {"責務": "画像の品質を表示名に変える", "処理": "low・medium・high を「低」「中」「高」に変える", "引数": {"quality": "画像の品質（str: low・medium・high）"}, "戻り値": "表示名（str）", "エラー": {"TypeError": "str 以外", "ValueError": "low・medium・high 以外の時"}}
def neo_chat_image_quality_label(quality: str) -> str:
    # str 以外は型エラーにする
    if not isinstance(quality, str):
        raise TypeError("quality は str で指定してください")
    # 品質ごとの表示名
    labels = {"low": "低", "medium": "中", "high": "高"}
    # 対応しない品質は値エラーにする
    if quality not in labels:
        raise ValueError("quality は low・medium・high のいずれかにしてください")
    return labels[quality]
