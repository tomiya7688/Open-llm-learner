# 判断: 純粋関数。副作用なし。
# 名前の検査は長さだけを見る。範囲外は ValueError ではなく problems に理由を入れて返す。


# {"責務": "モデルの名前が空でなく 80 字以下かを検査する", "処理": "name が空または 80 字を超えるなら problems に「名前の形式が違う」を入れ、それ以外は ok にする", "引数": {"name": "モデルの名前（str）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "name が str でない"}}
def neo_model_name_check_u9021(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空または 80 字を超える名前は形式違いとして扱う
    if name == "" or len(name) > 80:
        return {"ok": False, "problems": ["名前の形式が違う"]}
    return {"ok": True, "problems": []}
