# 判断: 純粋関数。副作用なし。キーの値は戻り値に含めない。


# {"責務": "API キーが設定されているかを確かめる", "処理": "str 型を確認し、空でなければ ok、空なら problems に理由を入れる。キーの値は戻り値に入れない", "引数": {"api_key": "API キー（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "api_key が str でない（bool を含む）"}}
def neo_api_key_present_check_u9014(api_key: str) -> dict:
    # 型を先に確認する（str 以外は受け付けない）
    if isinstance(api_key, bool) or not isinstance(api_key, str):
        raise TypeError("api_key は str で指定してください")
    # 空文字のみを未設定とみなす（値そのものは結果に含めない）
    if api_key:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["API キーが未設定"]}
