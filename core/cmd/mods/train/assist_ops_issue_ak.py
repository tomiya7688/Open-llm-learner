"""手法の登録簿と端子の型検査（method_registry）を、要求の op（utility_registry_check）として呼べるようにする入口です。
"""

import method_registry


# {"責務":{"run_registry_check":"手法の契約の列と接続の列を受け取り、登録簿を作って接続の型検査の結果を返す"}, "処理":["params が辞書かを確かめる","providers と flow の項目があるかを確かめる","providers の各要素から name と contract を取り出して register で登録簿を作る","flow を check_flow で検査し、結果を result として返す"], "引数":{"params":"要求の辞書。providers は {name, contract} の列、flow は接続の列"}, "戻り値":"{\"result\": check_flow の結果（ok と problems）}", "副作用":"なし", "エラー":"params が辞書でない時は TypeError、項目の不足や不正は ValueError（日本語）"}
def run_registry_check(params):
    if not isinstance(params, dict):
        raise TypeError("要求は辞書で指定してください")
    missing = [key for key in ("providers", "flow") if key not in params]
    if missing:
        raise ValueError(f"必要な項目がありません: {', '.join(missing)}")
    providers = params["providers"]
    if not isinstance(providers, list):
        raise ValueError("providers は列で指定してください")
    # 登録簿は元を変えない register を一つずつ重ねて作ります。
    registry = {}
    for index, provider in enumerate(providers):
        if not isinstance(provider, dict):
            raise ValueError(f"providers の {index} 番目は辞書で指定してください")
        absent = [key for key in ("name", "contract") if key not in provider]
        if absent:
            raise ValueError(f"providers の {index} 番目に必要な項目がありません: {', '.join(absent)}")
        registry = method_registry.register(registry, provider["name"], provider["contract"])
    return {"result": method_registry.check_flow(registry, params["flow"])}


# {"責務":{"OPS":"op 名と処理関数の対応表"}, "処理":["utility_registry_check を run_registry_check に対応づける"], "引数":{}, "戻り値":"op 名から関数への辞書", "副作用":"なし", "エラー":"なし"}
OPS = {"utility_registry_check": run_registry_check}
