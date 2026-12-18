# 判断: 純粋関数。副作用なし。


# 対応している待ち受けの宛先の集まり
_SUPPORTED_HOSTS = ("local", "localhost", "0.0.0.0")


# {"責務": "待ち受けの宛先が対応している値かを確かめる", "処理": "str 型を確認し、local・localhost・0.0.0.0 のいずれかなら ok、それ以外は problems に理由を入れる", "引数": {"host": "待ち受けの宛先（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "host が str でない（bool を含む）"}}
def neo_server_host_check(host: str) -> dict:
    # 型を先に確認する（str 以外は受け付けない）
    if isinstance(host, bool) or not isinstance(host, str):
        raise TypeError("host は str で指定してください")
    # 対応する宛先と完全一致するかを確認する
    if host in _SUPPORTED_HOSTS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["宛先が未対応"]}
