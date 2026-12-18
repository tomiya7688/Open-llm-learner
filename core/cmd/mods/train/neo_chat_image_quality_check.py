# 判断: 純粋関数。副作用なし。


# {"責務": "画像の品質が許容される値かを検査する", "処理": "low・medium・high のいずれかなら ok にし、それ以外は problems に入れる", "引数": {"quality": "画像の品質（str）"}, "戻り値": {"ok": "許容値なら true（bool）", "problems": "不許容の説明の一覧（list[str]）"}, "エラー": {"TypeError": "str 以外"}}
def neo_chat_image_quality_check(quality: str) -> dict:
    # str 以外は型エラーにする
    if not isinstance(quality, str):
        raise TypeError("quality は str で指定してください")
    # 許容する品質の一覧
    allowed = ("low", "medium", "high")
    # 許容値以外は問題として返す
    if quality in allowed:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["quality は low・medium・high のいずれかにしてください"]}
