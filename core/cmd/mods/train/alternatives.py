# 回答の複数案（U2010）。同じ入力から案を複数作る。案の数は 1〜3 で、既定は 1（従来の一件の返答と同じ）。
# {"責務":{"module":"案の数の検査、案ごとの要求の作り方（乱数の種と温度）、案の一覧を返す作成、学習画面の op（alternatives_text）"},
#  "処理":["count_of で案の数を検査する","plan_bodies で案ごとの要求を作る","make_alternatives で案を作り、一覧を足す","alternatives_op は package_run を使う"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

# 案の数の範囲と既定（U2010）
ALT_MIN = 1
ALT_MAX = 3
ALT_DEFAULT = 1
# 案が二つ以上の時、温度が 0 だと同じ文しか出ないため、この温度に上げる
SAMPLE_TEMPERATURE = 0.8


# {"責務":{"count_of":"要求の alternatives を案の数として検査して返す（省略時は 1）"},
#  "処理":["キーが無ければ既定の 1 を返す","整数（真偽値を除く）で 1〜3 の範囲かを確かめる"],
#  "引数":{"req":"要求の辞書（alternatives は省略可）"},"戻り値":"案の数（整数）",
#  "エラー":"整数でない・範囲外（真偽値を含む）は ValueError"}
def count_of(req):
    # 要求に案の数が無ければ、従来どおり一件にする
    if "alternatives" not in req:
        return ALT_DEFAULT
    n = req["alternatives"]
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("alternatives は 1 から 3 の整数にしてください")
    if not ALT_MIN <= n <= ALT_MAX:
        raise ValueError("alternatives は 1 から 3 の整数にしてください")
    return n


# {"責務":{"plan_bodies":"案ごとの要求の辞書を作る。案の数だけ、乱数の種をずらす"},
#  "処理":["alternatives を除いた要求を複製する","種は要求の seed（省略時 0）から一つずつ増やす","案が二つ以上で温度が 0 の時は SAMPLE_TEMPERATURE にする"],
#  "引数":{"req":"要求の辞書","count":"案の数（count_of の結果）"},"戻り値":"要求の辞書の一覧（長さは count）",
#  "エラー":"seed が整数でなければ ValueError"}
def plan_bodies(req, count):
    base = req.get("seed", 0)
    if isinstance(base, bool) or not isinstance(base, int):
        raise ValueError("seed は整数にしてください")
    common = {k: v for k, v in req.items() if k != "alternatives"}
    bodies = []
    for i in range(count):
        body = dict(common, seed=base + i)
        # 案を二つ以上作る時は、温度 0 だと全部同じになるので、温度を上げる
        if count > 1 and not body.get("temperature"):
            body["temperature"] = SAMPLE_TEMPERATURE
        bodies.append(body)
    return bodies


# {"責務":{"make_alternatives":"要求の案の数だけ run を呼び、案の一覧を付けて返す。案が一つなら run の結果をそのまま返す"},
#  "処理":["count_of で案の数を検査する","plan_bodies で案ごとの要求を作る","案が一つなら run の結果を返す","二つ以上なら、先頭の結果に alternatives（各案の text の一覧）を足して返す"],
#  "引数":{"run":"要求の辞書を受けて結果の辞書（text を持つ）を返す関数","req":"alternatives を含みうる要求の辞書"},
#  "戻り値":"先頭の案の結果の辞書（案が二つ以上なら alternatives を含む）",
#  "エラー":"案の数・seed の誤りは ValueError。run の誤りはそのまま渡す"}
def make_alternatives(run, req):
    count = count_of(req)
    bodies = plan_bodies(req, count)
    if count == 1:
        return run(bodies[0])
    results = [run(body) for body in bodies]
    out = dict(results[0])
    out["alternatives"] = [str(r.get("text", "")) for r in results]
    return out


# {"責務":{"alternatives_op":"学習画面の op（alternatives_text）。パッケージの会話モデルで案を作る。文の生成（kind は text）だけを扱う"},
#  "処理":["kind が無いか text だけを受け付ける","package_dir を使い、package_run で make_alternatives を呼ぶ"],
#  "引数":{"req":"package_dir・text・alternatives（省略可）・max_new_tokens・temperature・seed"},
#  "戻り値":{"案の結果":"make_alternatives の結果（alternatives を含みうる）"},
#  "エラー":"kind が text 以外・案の数の誤りは ValueError"}
def alternatives_op(req):
    import package  # 重い読込みは使う時まで遅らせる
    kind = req.get("kind", "text")
    if kind != "text":
        raise ValueError("案は文の生成（kind が text）だけで使えます")
    pkg = req.get("package_dir")

    def run(body):
        # 一件の文の生成。成果物の場所を足して package_run へ渡す
        return package.package_run(dict(body, package_dir=pkg))

    return make_alternatives(run, req)
