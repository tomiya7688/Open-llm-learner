# 固定予算の容量の再利用の計画を立てる純粋関数（Issue #89）。学習や重みの複写は行わず、サイズは入力のデータとして扱う。
# 標準ライブラリのみを使う。


# {"責務":"単位の入力（名前・パラメータ数・使用率）を検査し、正規化した辞書の列にする","処理":["units が列か確かめる","各単位の名前・params・usage の型と範囲を確かめる","名前の重複を検査する"],"引数":{"units":"単位の列"},"戻り値":"正規化した単位の辞書の list","エラー":"型や範囲が不正、または名前が重複する時は ValueError"}
def _validate_units(units):
    if not isinstance(units, list):
        raise ValueError("units は列（list）で指定してください")
    seen = set()
    checked = []
    for index, unit in enumerate(units):
        if not isinstance(unit, dict):
            raise ValueError(f"units[{index}] は辞書で指定してください")
        for key in ("name", "params", "usage"):
            if key not in unit:
                raise ValueError(f"units[{index}] に {key} がありません")
        name = unit["name"]
        if not isinstance(name, str) or name == "":
            raise ValueError(f"units[{index}] の name は空でない文字列で指定してください")
        if name in seen:
            raise ValueError(f"単位の名前が重複しています: {name}")
        seen.add(name)
        params = unit["params"]
        if isinstance(params, bool) or not isinstance(params, int) or params < 0:
            raise ValueError(f"{name} の params は 0 以上の整数で指定してください")
        usage = unit["usage"]
        if isinstance(usage, bool) or not isinstance(usage, (int, float)):
            raise ValueError(f"{name} の usage は数で指定してください")
        if not 0.0 <= float(usage) <= 1.0:
            raise ValueError(f"{name} の usage は 0 以上 1 以下で指定してください")
        checked.append({"name": name, "params": params, "usage": float(usage)})
    return checked


# {"責務":"予算の値と回数を検査する","処理":["budget_params が 0 以上の整数か確かめる","rounds が 1 以上の整数か確かめる"],"引数":{"budget_params":"総パラメータ予算","rounds":"計画する回数"},"戻り値":"なし","エラー":"型や範囲が不正な時は ValueError"}
def _validate_budget_and_rounds(budget_params, rounds):
    if isinstance(budget_params, bool) or not isinstance(budget_params, int) or budget_params < 0:
        raise ValueError("budget_params は 0 以上の整数で指定してください")
    if isinstance(rounds, bool) or not isinstance(rounds, int) or rounds < 1:
        raise ValueError("rounds は 1 以上の整数で指定してください")


# {"責務":"1 ラウンド分の再利用を決める（使用率の低い単位から、合計が予算以下になるまで取り除く）","処理":["使用率の昇順・名前順に並べる","合計が予算を超える間、先頭の単位を再利用に回し、そのパラメータ数を合計から引く","残った単位と合計を返す"],"引数":{"working":"このラウンドに入る単位の辞書の list（前のラウンドで残った単位）","budget_params":"総パラメータ予算"},"戻り値":"(再利用する名前の list, 残る単位の list, 残りの合計)","エラー":"なし"}
def _recycle_one_round(working, budget_params):
    ordered = sorted(working, key=lambda unit: (unit["usage"], unit["name"]))
    total = sum(unit["params"] for unit in ordered)
    recycled = []
    index = 0
    # 合計が予算以下になるか、取り除く単位がなくなるまで続ける
    while total > budget_params and index < len(ordered):
        unit = ordered[index]
        recycled.append(unit["name"])
        total -= unit["params"]
        index += 1
    kept = ordered[index:]
    # 元の入力の順序に戻さず、使用率順のまま残す（ラウンドの結果を安定させるため）
    return recycled, kept, total


# {"責務":"複数ラウンドの再利用計画を立て、予算内に収まるかを判定する（予算を単独で超える単位が無い時だけ収まる）","処理":["units と予算と回数を検査する","ラウンドごとに前のラウンドで残った単位へ同じ規則を適用する","再利用された単位は以後のラウンドの候補にしない","最後の合計が予算以下なら within_budget を真にする"],"引数":{"units":"単位の列。各要素は name（文字列）・params（0 以上の整数）・usage（0 から 1 の数）","budget_params":"総パラメータ予算（0 以上の整数）","rounds":"計画するラウンド数（1 以上の整数）"},"戻り値":"{\"rounds\": [{\"round\", \"recycle\", \"kept\", \"params_after\"}], \"within_budget\": bool}","副作用":"なし","エラー":"型・範囲が不正、または名前が重複する時は ValueError"}
def plan_recycle(units, budget_params, rounds):
    checked = _validate_units(units)
    _validate_budget_and_rounds(budget_params, rounds)
    working = checked
    plan_rounds = []
    for round_no in range(1, rounds + 1):
        recycled, kept, total = _recycle_one_round(working, budget_params)
        plan_rounds.append({
            "round": round_no,
            "recycle": recycled,
            "kept": [unit["name"] for unit in kept],
            "params_after": total,
        })
        # 次のラウンドは残った単位だけを入力にする
        working = kept
    # 予算を一つの単位だけで超えるものは、どの順で取り除いても常駐できない（#89 の判定の修正）
    oversized = sorted(unit["name"] for unit in checked if unit["params"] > budget_params)
    return {"rounds": plan_rounds, "oversized": oversized, "within_budget": not oversized}
