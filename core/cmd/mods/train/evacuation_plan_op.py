# 退避計画の読取り操作と表示文字列（K01）。ファイルには触れない。
# {"責務":{"module":"E07 の plan_evacuation を使い、退避対象の一覧と合計バイトを読取り操作として返し、表示用の1行を作る"},
#  "処理":["utility_evacuation_plan_op で params の項目を検査して plan_evacuation を呼ぶ","移す対象の名前から items（名前とバイト数）を作り、合計バイトを数える","format_evacuation_summary で件数と合計バイトを日本語の1行にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"外部":"E07（evacuation_plan.plan_evacuation）のみ"}
from evacuation_plan import plan_evacuation


# {"責務":{"_required_keys":"params に必要な項目が揃っているかを確かめる"},
#  "引数":{"params":"検査する dict","keys":"必要な項目名の一覧"},
#  "戻り値":"なし",
#  "エラー":"dict でない・項目が欠けている時は ValueError"}
def _required_keys(params, keys):
    if not isinstance(params, dict):
        raise ValueError("params は dict である必要があります")
    for key in keys:
        if key not in params:
            raise ValueError(f"params に {key} がありません")


# {"責務":{"utility_evacuation_plan_op":"容量不足時の退避対象を読取り操作として求め、一覧と合計バイトを返す（ファイルには触れない）"},
#  "処理":["params に generations・free_bytes・need_bytes があるか検査する","plan_evacuation を呼び、移す名前の順序を保ったまま generations から対象を取り出す","対象の名前とバイト数を items にし、bytes の合計を total_bytes にする"],
#  "引数":{"params":"{generations: [{name, step, bytes}], free_bytes: int, need_bytes: int}。E07 の plan_evacuation と同じ項目"},
#  "戻り値":{"items":"退避対象の一覧（古い順）。各要素は {name: str, bytes: int}","total_bytes":"items の bytes の合計（int）"},
#  "エラー":{"ValueError":"params が dict でない・項目が欠けている、または plan_evacuation が ValueError を出した時"},
#  "補足":{"空":"退避対象が無ければ items は空、total_bytes は 0"}}
def utility_evacuation_plan_op(params):
    # 必要な項目の検査（値の細かい検査は plan_evacuation に任せる）
    _required_keys(params, ("generations", "free_bytes", "need_bytes"))

    plan = plan_evacuation(params["generations"], params["free_bytes"], params["need_bytes"])

    # 名前からバイト数を引けるように索引を作る（名前は plan_evacuation で重複が禁じられている）
    size_by_name = {item["name"]: item["bytes"] for item in params["generations"]}

    # 移す順序（古い順）を保って一覧にする
    items = [{"name": name, "bytes": size_by_name[name]} for name in plan["move"]]
    total_bytes = sum(item["bytes"] for item in items)
    return {"items": items, "total_bytes": total_bytes}


# {"責務":{"format_evacuation_summary":"utility_evacuation_plan_op の結果を、件数と合計バイトの日本語1行にする"},
#  "処理":["result に items と total_bytes があるか検査する","items の件数と total_bytes を埋め込んだ1行を作る"],
#  "引数":{"result":"utility_evacuation_plan_op が返した dict"},
#  "戻り値":"例: 退避対象は 2 件、合計 3072 バイトです。",
#  "エラー":"result が dict でない・項目が欠けている・items が list でない・total_bytes が int でない時は ValueError",
#  "副作用":"なし（純粋関数）"}
def format_evacuation_summary(result):
    if not isinstance(result, dict):
        raise ValueError("result は dict である必要があります")
    if "items" not in result or "total_bytes" not in result:
        raise ValueError("result に items と total_bytes が必要です")
    items = result["items"]
    total_bytes = result["total_bytes"]
    if not isinstance(items, list):
        raise ValueError("items は list である必要があります")
    if isinstance(total_bytes, bool) or not isinstance(total_bytes, int):
        raise ValueError("total_bytes は int である必要があります")

    # 件数と合計を1行にまとめる
    return f"退避対象は {len(items)} 件、合計 {total_bytes} バイトです。"
