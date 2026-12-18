# 判断: 純粋関数。副作用なし。
# {"責務": "GPU 名を表示用の一行にする", "処理": "前後の空白を除き、空なら「GPU なし」、空でなければ「GPU: 名前」の形で返す", "引数": {"name": "GPU 名（str）"}, "戻り値": "表示用の一行文字列（str）", "エラー": {"TypeError": "name が str でない（bool を含む）"}}
def gpu_name_label(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 前後の空白を除いてから空かどうかを判定する
    stripped = name.strip()
    if stripped == "":
        return "GPU なし"
    return f"GPU: {stripped}"
