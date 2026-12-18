# 判断: 純粋関数。副作用なし。マニフェストは dict とみなし、そのキーで必須キーの有無を見る。


# {"責務": "マニフェストに必須キーが全部あるかを検査する", "処理": "必須キーのうち、マニフェストの dict に無いものを名前順に並べ、無ければ ok、あれば problems に列挙する", "引数": {"manifest": "マニフェスト。dict（そのキーを検査する）", "required_keys": "必須キーの一覧。str の list"}, "戻り値": "{\"ok\": bool, \"problems\": [str]}。足りないキーは 1 件ずつ「必須キーが不足: キー名」として入る", "エラー": {"TypeError": "manifest が dict でない、required_keys が list でない、または要素が str でない"}}
def neo_manifest_key_check_u8934(manifest: dict, required_keys: list) -> dict:
    # 型を先に確認する
    if not isinstance(manifest, dict):
        raise TypeError("manifest は dict で指定してください")
    if not isinstance(required_keys, list):
        raise TypeError("required_keys は list で指定してください")
    for key in required_keys:
        if not isinstance(key, str):
            raise TypeError("required_keys の要素は str で指定してください")
    # 重複を除いて名前順に並べ、マニフェストに無いキーを集める
    missing = sorted(set(key for key in required_keys if key not in manifest))
    problems = [f"必須キーが不足: {key}" for key in missing]
    return {"ok": len(problems) == 0, "problems": problems}
