# 手法の登録簿に手法の仕様を追加する純粋な関数。読み込みやファイル I/O はしない。標準ライブラリのみ。
# 判断: 登録簿は {id: spec} の dict。追加は新しい dict を返し、引数の registry は書き換えない
# 判断: spec の必須項目は "id"（str）・"kind"（str）・"resource"（str）・"verified"（bool）。項目の型が違えば TypeError にする
# 判断: id は空文字を許さない（空の id は ValueError）
# 判断: spec の他の項目は許す。値は deepcopy で複製し、引数の spec と共有しない
# 判断: spec の id と登録簿のキーは同じ値として扱い、追加先のキーは spec の id にする

import copy


# {"責務":{"register_method":"手法の仕様を検査し、登録簿に加えた新しい登録簿を返す"},
#  "処理":["registry と spec が dict か確かめる","必須項目が揃っているか確かめる","必須項目の型と id が空でないか確かめる","id が登録簿に既にあれば ValueError にする","registry を複製し、spec の複製を id のキーで加える","新しい登録簿を返す"],
#  "引数":{"registry":"登録済みの手法の辞書 {id: spec}（書き換えない）","spec":"追加する手法の仕様の辞書。id・kind・resource・verified を必ず含む"},
#  "戻り値":{"registry":"spec を加えた新しい辞書（引数の registry とは別の dict）"},
#  "副作用":"なし（引数の registry と spec は変えない）",
#  "エラー":{"TypeError":"registry か spec が dict でない時、必須項目の型が違う時","ValueError":"必須項目が欠けている時、id が空の時、同じ id が既に登録されている時"},
#  "補足":["spec の他の項目は検査せず、そのまま複製して保存する"]}
def register_method(registry: dict, spec: dict) -> dict:
    # 型を確かめる
    if not isinstance(registry, dict):
        raise TypeError("registry は dict で指定してください")
    if not isinstance(spec, dict):
        raise TypeError("spec は dict で指定してください")

    # 必須項目が揃っているかを確かめる
    required = ("id", "kind", "resource", "verified")
    missing = [key for key in required if key not in spec]
    if missing:
        raise ValueError("spec に必須項目がありません: " + ", ".join(missing))

    # 必須項目の型を確かめる
    if not isinstance(spec["id"], str):
        raise TypeError("id は str で指定してください")
    if not isinstance(spec["kind"], str):
        raise TypeError("kind は str で指定してください")
    if not isinstance(spec["resource"], str):
        raise TypeError("resource は str で指定してください")
    if not isinstance(spec["verified"], bool):
        raise TypeError("verified は bool で指定してください")

    # 空の id は登録のキーにできないので止める
    method_id = spec["id"]
    if method_id == "":
        raise ValueError("id は空でない文字列で指定してください")

    # 同じ id が既にあれば上書きせず止める
    if method_id in registry:
        raise ValueError("同じ id が既に登録されています: " + method_id)

    # 引数を書き換えないよう、登録簿と spec を複製して新しい辞書を作る
    new_registry = dict(registry)
    new_registry[method_id] = copy.deepcopy(spec)
    return new_registry
