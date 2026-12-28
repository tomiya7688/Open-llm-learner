"""層の逐次読込（先読み窓つき）・専門家の LRU キャッシュ・LoRA 学習の計画を、標準ライブラリだけで作る純粋関数の集まりです。

重みの読込・学習・GPU の利用は行いません。計画を辞書の列と数値として返すだけです。
"""

from collections import OrderedDict


# {"責務":{"_is_int":"値が整数として使えるかを判定する（真偽値は整数に含めない）"},"処理":["bool を除いて int かを確かめる"],"引数":{"値":"判定する値"},"戻り値":"整数なら真、そうでなければ偽","副作用":"なし","エラー":"なし"}
def _is_int(value):
    # bool は int の部分型なので、真偽値を数値として通さないために除く
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_check_positive_int":"値が1以上の整数かを検査し、違えば日本語の ValueError にする"},"処理":["整数でなければ ValueError にする","1 より小さければ ValueError にする"],"引数":{"value":"検査する値","name":"エラー文に出す項目名"},"戻り値":"なし","副作用":"なし","エラー":"整数でない、または1未満の時は ValueError（日本語）"}
def _check_positive_int(value, name):
    # 型の誤りと値の誤りを、どの項目かが分かる文で区別して止める
    if not _is_int(value):
        raise ValueError(f"{name} は整数で指定してください")
    if value < 1:
        raise ValueError(f"{name} は1以上で指定してください")


# {"責務":"層の名前の列を、先読み窓つきの逐次読込の計画（ステップ列）にする","処理":["layers が空でない list で名前が重複しないかを検査する","window が1以上の整数かを検査する","各 step で窓に新しく入る層を load、直前の層を evict、実行する層を run にする"],"引数":{"layers":"実行順の層の名前の list（空でない文字列）","window":"同時に常駐してよい層の数（現在の層と先読みを含む、1以上）"},"戻り値":"[{\"step\": 整数, \"load\": [名前], \"run\": 名前, \"evict\": [名前]}] の list","副作用":"なし（重みは読まない）","エラー":"layers・window・層の名前の誤りは ValueError（日本語）"}
def plan_layer_stream(layers, window):
    # 入力の型と値を先に検査し、誤りがあれば計画を作らずに止める
    if not isinstance(layers, list):
        raise ValueError("layers は名前の list で指定してください")
    if not layers:
        raise ValueError("layers は1件以上必要です")
    for name in layers:
        if not isinstance(name, str) or not name:
            raise ValueError("layers の各項目は空でない文字列にしてください")
    if len(set(layers)) != len(layers):
        raise ValueError("layers に同じ名前の層があります")
    _check_positive_int(window, "window")

    # 各 step の計画を順に作る。step i の常駐は layers[i:i+window] である
    count = len(layers)
    plan = []
    for index in range(count):
        if index == 0:
            # 最初の step は窓の全体（現在の層と先読み）をまとめて読む
            load = layers[0:min(window, count)]
        else:
            # 2 つ目以降は窓の末尾に新しく入る層だけを読む
            tail = index + window - 1
            load = [layers[tail]] if tail < count else []
        # 直前の層は窓の外（後ろ）に出るので取り除く
        evict = [layers[index - 1]] if index >= 1 else []
        plan.append({
            "step": index,
            "load": list(load),
            "run": layers[index],
            "evict": evict,
        })
    return plan


# {"責務":"アクセス列を LRU（最近最も使われていないもの）の容量つきキャッシュで処理し、ヒット数・ミス数・常駐の鍵を返す","処理":["accesses が list かを検査する","capacity が1以上の整数かを検査する","各鍵を順に見て、あればヒットとして末尾へ移し、なければミスとして入れ、容量を超えたら先頭（最古）を捨てる"],"引数":{"accesses":"鍵（文字列）の list。アクセスの順","capacity":"常駐できる鍵の数（1以上）"},"戻り値":"{\"hits\": 整数, \"misses\": 整数, \"resident\": [鍵]}（resident は古い順）","副作用":"なし","エラー":"accesses・capacity・鍵の型や値の誤りは ValueError（日本語）"}
def lru_cache(accesses, capacity):
    # 入力の誤りを先に止め、キャッシュの状態を汚さないようにする
    if not isinstance(accesses, list):
        raise ValueError("accesses は list で指定してください")
    _check_positive_int(capacity, "capacity")

    # OrderedDict の順序を「古い → 新しい」として LRU の並びに使う
    cache = OrderedDict()
    hits = 0
    misses = 0
    for key in accesses:
        if not isinstance(key, str):
            raise ValueError("accesses の各項目は文字列にしてください")
        if key in cache:
            # ヒットしたら末尾（最近使った側）へ移す
            hits += 1
            cache.move_to_end(key)
        else:
            misses += 1
            cache[key] = True
            if len(cache) > capacity:
                # 容量を超えたら最も古い鍵を捨てる
                cache.popitem(last=False)
    return {"hits": hits, "misses": misses, "resident": list(cache.keys())}


# {"責務":"LoRA の対象モジュール群から、学習可能パラメータ数と学習 step 数の計画を作る","処理":["rank と steps が1以上の整数かを検査する","modules が1件以上の list で、各項目の name・in・out を検査する","各モジュールの rank*(in+out) を合計し、1 step あたりの更新量として同じ値を入れる"],"引数":{"modules":"[{\"name\": 文字列, \"in\": 1以上の整数, \"out\": 1以上の整数}] の list","rank":"LoRA の rank（1以上）","steps":"学習の step 数（1以上）"},"戻り値":"{\"trainable_params\": 整数, \"per_step_params\": 整数, \"steps\": 整数}","副作用":"なし（学習はしない）","エラー":"rank・steps・modules の型や値の誤りは ValueError（日本語）"}
def plan_lora_steps(modules, rank, steps):
    # 数値の項目を先に検査してから、モジュールの一覧を検査する
    _check_positive_int(rank, "rank")
    _check_positive_int(steps, "steps")
    if not isinstance(modules, list) or not modules:
        raise ValueError("modules は1件以上の list で指定してください")

    # 各モジュールの LoRA の A（in×rank）と B（rank×out）の要素数を合計する
    total = 0
    for module in modules:
        if not isinstance(module, dict):
            raise ValueError("modules の各項目は辞書にしてください")
        name = module.get("name")
        if not isinstance(name, str) or not name:
            raise ValueError("modules の name は空でない文字列にしてください")
        for key in ("in", "out"):
            value = module.get(key)
            if not _is_int(value) or value < 1:
                raise ValueError(f"modules の {key} は1以上の整数にしてください")
        total += rank * (module["in"] + module["out"])
    return {
        "trainable_params": total,
        "per_step_params": total,
        "steps": steps,
    }
