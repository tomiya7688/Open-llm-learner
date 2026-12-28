"""モデルの能力（capability）の宣言と、タスクが要求する能力との照合を行う標準ライブラリだけの モジュールです。

モデルは能力ごとに 0〜5 の水準を宣言します。タスクは能力ごとに必要な最低水準を宣言します。
照合は不足している能力を一覧にするだけで、モデルの読み込みや実行は行いません。
宣言はただのデータであり、このモジュールは外部のライブラリや学習の状態に触れません。
"""

# 能力の名前の固定一覧です。宣言と要求はこの名前だけを使えます。
CAPABILITY_NAMES = ("翻訳", "要約", "校正", "チャット", "検索", "分類", "コード", "長文")

# 水準の最小値と最大値です。0 は能力がないことを表します。
LEVEL_MIN = 0
LEVEL_MAX = 5


# {"責務":"能力の水準が整数で 0〜5 の範囲にあることを確かめる","処理":["bool を除く int 型かを確かめる","範囲外なら ValueError にする"],"引数":{"value":"検査する水準","label":"エラー文に出す呼び名"},"戻り値":"なし","エラー":"整数でないか範囲外の時 ValueError（日本語）"}
def _check_level(value, label):
    # bool は int の一種なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label}の水準は整数で指定してください")
    if value < LEVEL_MIN or value > LEVEL_MAX:
        raise ValueError(f"{label}の水準は {LEVEL_MIN}〜{LEVEL_MAX} の範囲で指定してください")


# {"責務":"能力の名前が固定一覧にあることを確かめる","処理":["文字列でない時は ValueError にする","一覧にない名前は ValueError にする"],"引数":{"name":"検査する能力の名前"},"戻り値":"なし","エラー":"文字列でないか一覧にない時 ValueError（日本語）"}
def _check_name(name):
    # 名前は文字列でなければならない
    if not isinstance(name, str):
        raise ValueError("能力の名前は文字列で指定してください")
    # 固定一覧にない名前は拒否する
    if name not in CAPABILITY_NAMES:
        raise ValueError(f"未知の能力の名前です: {name}")


# {"責務":"能力の辞書を検査し、モデルの宣言（record）を作る","処理":["model が文字列かを確かめる","capabilities が辞書かを確かめる","各名前と水準を検査する","辞書の複製を入れた record を返す"],"引数":{"model":"モデルの名前","capabilities":"能力の名前から水準（0〜5 の整数）への辞書"},"戻り値":"{\"model\": str, \"capabilities\": dict} の辞書","副作用":"なし（入力の辞書は変更しない）","エラー":"型や名前や水準が誤る時 ValueError（日本語）"}
def make_record(model, capabilities):
    # モデルの名前は文字列でなければならない
    if not isinstance(model, str):
        raise ValueError("モデルの名前は文字列で指定してください")
    # 能力は辞書でなければならない
    if not isinstance(capabilities, dict):
        raise ValueError("能力は辞書で指定してください")
    # 名前と水準を一つずつ検査し、複製を作る
    copied = {}
    for name, level in capabilities.items():
        _check_name(name)
        _check_level(level, name)
        copied[name] = level
    return {"model": model, "capabilities": copied}


# {"責務":"要求の辞書を検査する","処理":["required が辞書かを確かめる","各名前と必要な水準を検査する"],"引数":{"required":"能力の名前から必要な最低水準への辞書"},"戻り値":"検査済みの要求の辞書（複製）","副作用":"なし","エラー":"型や名前や水準が誤る時 ValueError（日本語）"}
def _check_required(required):
    # 要求は辞書でなければならない
    if not isinstance(required, dict):
        raise ValueError("要求は辞書で指定してください")
    # 名前と必要な水準を検査し、複製を作る
    copied = {}
    for name, need in required.items():
        _check_name(name)
        _check_level(need, name)
        copied[name] = need
    return copied


# {"責務":"record が能力を満たすかを照合し、不足している能力を一覧にする","処理":["record と required を検査する","名前の昇順に required を見る","宣言がない能力は水準 0 として扱う","必要な水準に届かない能力を missing に入れる"],"引数":{"record":"make_record の戻り値と同じ形の辞書","required":"能力の名前から必要な最低水準への辞書"},"戻り値":"{\"ok\": bool, \"missing\": [{\"name\": str, \"have\": int, \"need\": int}]}（missing は名前の昇順）","副作用":"なし","エラー":"record や required の型・名前・水準が誤る時 ValueError（日本語）"}
def match(record, required):
    # record の形を検査する（宣言の辞書を作り直して確かめる）
    if not isinstance(record, dict) or "model" not in record or "capabilities" not in record:
        raise ValueError("record は model と capabilities を持つ辞書で指定してください")
    checked = make_record(record["model"], record["capabilities"])
    need_map = _check_required(required)
    have_map = checked["capabilities"]
    # 名前の昇順に並べて、届かない能力だけを集める
    missing = []
    for name in sorted(need_map):
        have = have_map.get(name, LEVEL_MIN)
        need = need_map[name]
        if have < need:
            missing.append({"name": name, "have": have, "need": need})
    return {"ok": not missing, "missing": missing}


# {"責務":"要求を満たすモデルの名前を、能力の水準の合計の多い順に並べる","処理":["records が一覧かを確かめる","各 record を make_record で検査する","match で要求を満たすものだけを残す","水準の合計の降順、同じなら名前の昇順に並べる"],"引数":{"records":"モデルの宣言（model と capabilities を持つ辞書）の一覧","required":"能力の名前から必要な最低水準への辞書"},"戻り値":"要求を満たすモデルの名前の一覧","副作用":"なし","エラー":"型や名前や水準が誤る時 ValueError（日本語）"}
def best_models(records, required):
    # 宣言の一覧は list か tuple でなければならない
    if not isinstance(records, (list, tuple)):
        raise ValueError("records は一覧で指定してください")
    # 要求を先に検査しておく
    need_map = _check_required(required)
    # 要求を満たすものだけを、水準の合計と名前を添えて集める
    candidates = []
    for raw in records:
        if not isinstance(raw, dict) or "model" not in raw or "capabilities" not in raw:
            raise ValueError("各 record は model と capabilities を持つ辞書で指定してください")
        record = make_record(raw["model"], raw["capabilities"])
        if not match(record, need_map)["ok"]:
            continue
        total = sum(record["capabilities"].values())
        candidates.append((-total, record["model"]))
    # 合計の降順、同じなら名前の昇順に並べる
    candidates.sort()
    return [name for _, name in candidates]
