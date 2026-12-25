# 実行時のメモリ配置を計画する純粋関数群です（Issue #55）。
# 重みの読み込み・移動・計測は行わず、MB の数値だけを扱います。標準ライブラリのみを使います。

# 容量の辞書が持つべき項目の名前です。
_CAPACITY_KEYS = ("vram_mb", "ram_mb", "storage_mb", "reserve_vram_mb", "reserve_ram_mb")


# {"責務":"サイズの値が0以上の整数であることを確かめる","処理":["bool を整数から除外する","int 以外なら ValueError にする","0未満なら ValueError にする"],"引数":{"value":"検査する値","label":"エラーに出す項目名"},"戻り値":"なし（不正な時だけ例外）","副作用":"なし","エラー":"不正な型や負の値は ValueError（日本語）"}
def _check_mb(value, label):
    # bool は int の仲間ですが、サイズとしては誤りなので除きます。
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} は整数で指定してください")
    if value < 0:
        raise ValueError(f"{label} は0以上で指定してください")


# {"責務":"層の列を検査し、名前と MB の組の列にそろえる","処理":["層の列が list かを確かめる","各層が dict で name と mb を持つかを確かめる","name が空でない str か、mb が0以上の整数かを確かめる","名前の重複があれば ValueError にする"],"引数":{"layers":"層の列。各要素は {name, mb}（実行順、先頭が最初）"},"戻り値":"(名前, MB) の list","副作用":"なし","エラー":"型や値の不正、名前の重複は ValueError（日本語）"}
def _check_layers(layers):
    if not isinstance(layers, list):
        raise ValueError("layers は列で指定してください")
    items = []
    seen = set()
    for index, layer in enumerate(layers):
        if not isinstance(layer, dict):
            raise ValueError(f"layers[{index}] は辞書で指定してください")
        if "name" not in layer or "mb" not in layer:
            raise ValueError(f"layers[{index}] には name と mb が必要です")
        name = layer["name"]
        if not isinstance(name, str) or name == "":
            raise ValueError(f"layers[{index}] の name は空でない文字列にしてください")
        _check_mb(layer["mb"], f"layers[{index}] の mb")
        # 同じ名前の層は配置先を一意に決められないため拒否します。
        if name in seen:
            raise ValueError(f"層の名前が重複しています: {name}")
        seen.add(name)
        items.append((name, layer["mb"]))
    return items


# {"責務":"容量の辞書を検査し、必要な項目を整数で取り出す","処理":["capacity が dict かを確かめる","5つの項目が揃っているかを確かめる","各項目が0以上の整数かを確かめる"],"引数":{"capacity":"vram_mb, ram_mb, storage_mb, reserve_vram_mb, reserve_ram_mb を持つ辞書"},"戻り値":"項目名から整数への辞書","副作用":"なし","エラー":"型の誤り・項目の不足・負の値は ValueError（日本語）"}
def _check_capacity(capacity):
    if not isinstance(capacity, dict):
        raise ValueError("capacity は辞書で指定してください")
    missing = [key for key in _CAPACITY_KEYS if key not in capacity]
    if missing:
        raise ValueError(f"capacity に必要な項目がありません: {', '.join(missing)}")
    result = {}
    for key in _CAPACITY_KEYS:
        _check_mb(capacity[key], f"capacity の {key}")
        result[key] = capacity[key]
    return result


# {"責務":"容量から、予備を除いた使用可能な VRAM・RAM・保存先の MB を求める","処理":["VRAM は vram_mb から reserve_vram_mb を引く（0未満は0）","RAM は ram_mb から reserve_ram_mb を引く（0未満は0）","保存先は予備を引かず storage_mb をそのまま使う"],"引数":{"cap":"_check_capacity が返した検査済みの容量の辞書"},"戻り値":"{vram, ram, storage} の使用可能 MB の辞書","副作用":"なし","エラー":"なし（検査済みの値を前提とする）"}
def _usable(cap):
    # 予備は使用可能量から引き、負になる場合は0にそろえます。
    return {
        "vram": max(0, cap["vram_mb"] - cap["reserve_vram_mb"]),
        "ram": max(0, cap["ram_mb"] - cap["reserve_ram_mb"]),
        "storage": cap["storage_mb"],
    }


# {"責務":"層を実行順に VRAM・RAM・保存先へ配置し、配置結果と方式を返す","処理":["層と容量を検査する","先頭の層から順に、VRAM に収まる間は VRAM へ入れる","VRAM に入らなくなったら残りを順に RAM へ入れる（RAM に入らなくなったら保存先へ）","保存先の合計が storage_mb を超えたら ValueError にする","配置の有無から mode を決め、残りの MB を計算する"],"引数":{"layers":"[{name: str, mb: int>=0}] の実行順の列","capacity":"vram_mb, ram_mb, storage_mb, reserve_vram_mb, reserve_ram_mb を持つ辞書"},"戻り値":"{vram: [名前], ram: [名前], storage: [名前], mode: str, left_mb: {vram: int, ram: int}}","副作用":"なし（純粋関数。実際の重みには触れない）","エラー":"型・値の不正、名前の重複、保存先の容量不足は ValueError（日本語）"}
def plan_placement(layers, capacity):
    items = _check_layers(layers)
    cap = _check_capacity(capacity)
    usable = _usable(cap)
    # 配置の段階は VRAM → RAM → 保存先の順に進み、一度進んだ段階へは戻りません。
    stage = "vram"
    vram, ram, storage = [], [], []
    used = {"vram": 0, "ram": 0}
    storage_total = 0
    for name, mb in items:
        if stage == "vram":
            if used["vram"] + mb <= usable["vram"]:
                vram.append(name)
                used["vram"] += mb
                continue
            stage = "ram"
        if stage == "ram":
            if used["ram"] + mb <= usable["ram"]:
                ram.append(name)
                used["ram"] += mb
                continue
            stage = "storage"
        storage.append(name)
        storage_total += mb
    if storage_total > usable["storage"]:
        raise ValueError(
            f"保存先の容量が足りません: 不足 {storage_total - usable['storage']} MB"
        )
    # 方式は、保存先を使えば storage_stream、RAM を使えば ram_offload、それ以外は vram_only です。
    if storage:
        mode = "storage_stream"
    elif ram:
        mode = "ram_offload"
    else:
        mode = "vram_only"
    return {
        "vram": vram,
        "ram": ram,
        "storage": storage,
        "mode": mode,
        "left_mb": {
            "vram": usable["vram"] - used["vram"],
            "ram": usable["ram"] - used["ram"],
        },
    }


# {"責務":"モデル全体の MB と容量から、必要な方式を名前で返す","処理":["total_mb と capacity を検査する","全体が使用可能な VRAM に収まれば vram_only","VRAM と RAM の合計に収まれば ram_offload","さらに保存先の合計まで含めて収まれば storage_stream","どれにも収まらなければ ValueError にする"],"引数":{"total_mb":"モデル全体のサイズ（MB、0以上の整数）","capacity":"plan_placement と同じ容量の辞書"},"戻り値":"mode の文字列（vram_only, ram_offload, storage_stream のいずれか）","副作用":"なし","エラー":"型・値の不正、どの保存先にも収まらない時は ValueError（日本語）"}
def auto_memory_mode(total_mb, capacity):
    _check_mb(total_mb, "total_mb")
    usable = _usable(_check_capacity(capacity))
    # 層を分割できる前提で、使用可能量を VRAM → RAM → 保存先の順に足し上げて判定します。
    vram_limit = usable["vram"]
    ram_limit = vram_limit + usable["ram"]
    storage_limit = ram_limit + usable["storage"]
    if total_mb <= vram_limit:
        return "vram_only"
    if total_mb <= ram_limit:
        return "ram_offload"
    if total_mb <= storage_limit:
        return "storage_stream"
    raise ValueError(
        f"どの保存先にも収まりません: 必要 {total_mb} MB、上限 {storage_limit} MB"
    )
