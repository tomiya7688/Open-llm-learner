# 利用者の target（RAM・VRAM・遅延）から Resolved Plan を作り、収まらない時は代替案を出す（U528）。
# {"責務":{"module":"target と設定から、推論・学習の資源の見積もりを推定・実測・保証の区別つきで返し、収まらない時は小さい recipe・量子化・短い文脈の候補を並べる"},
#  "処理":["resolve_plan: 設定を変えずに見積もりと判定を返す","find_alternatives: 収まる候補を並べる（勝手に設定は変えない）"],
#  "補足":["設計: docs/design/model-size-and-budget.md の 2・3・6・7","推定値を保証値として表示しない。保証は利用者が強制する上限（enforced）だけ"],
#  "副作用":{"ファイル":"なし"}}
import hardware
import timing
import user_profile

BYTES_PER_WEIGHT = {"fp32": 4.0, "fp16": 2.0, "int8": 1.0, "q4_0": 18 / 32}  # 重み 1 個あたりのバイト数（q4_0 は 32 個 18 バイト）
ESTIMATED = "estimated"  # 概算の式による値
MEASURED = "measured"  # 実際に測った値
GUARANTEED = "guaranteed_limit"  # 強制される上限（利用者が強制を宣言した時だけ）
MIN_CONTEXT = 16  # 文脈を縮める下限
MARGIN = 0.8  # 使ってよい割合（hardware.check_fits と同じ）


# {"責務":{"_entry","値と種別の組を作る"},"引数":{"value":"値","kind":"estimated・measured・guaranteed_limit"},"戻り値":{"entry":"value と kind の辞書"}}
def _entry(value, kind):
    return {"value": value, "kind": kind}


# {"責務":{"inference_bytes":"推論に要るおおよそのバイト数（重み + KV Cache）を返す。概算で実測ではない"},
#  "処理":["重み = パラメータ数 × 水準のバイト数","KV = 2 × 層数 × 文脈 × d_model × 2 バイト（fp16）"],
#  "引数":{"cfg":"学習設定（d_model・n_layer・context・arch・vocab_merges）","quant":"fp32・fp16・int8・q4_0"},
#  "戻り値":{"bytes":"概算のバイト数（int）"},"エラー":"未知の水準は ValueError"}
def inference_bytes(cfg, quant="fp32"):
    if quant not in BYTES_PER_WEIGHT:
        raise ValueError(f"量子化の水準は {', '.join(BYTES_PER_WEIGHT)} のどれかにしてください")
    weights = hardware._param_count(cfg) * BYTES_PER_WEIGHT[quant]
    kv = 2 * int(cfg.get("n_layer", 2)) * int(cfg.get("context", 64)) * int(cfg.get("d_model", 64)) * 2
    return int(weights + kv)


# {"責務":{"_limits":"target を検査して、使う上限を取り出す"},
#  "引数":{"target":"ram_bytes・vram_bytes・first_response_ms・enforced（いずれも省略可）"},
#  "戻り値":{"limits":"ram・vram・latency_ms（None は指定なし）"},"エラー":"数値でない・負の値は ValueError"}
def _limits(target):
    if not isinstance(target, dict):
        raise ValueError("target は辞書にしてください")
    out = {}
    for key, name in (("ram_bytes", "ram"), ("vram_bytes", "vram"), ("first_response_ms", "latency_ms")):
        v = target.get(key)
        if v is None:
            out[name] = None
            continue
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
            raise ValueError(f"{key} は 0 以上の数にしてください")
        out[name] = v
    return out


# {"責務":{"_evaluate":"1 つの設定と水準が target に収まるかを見積もる"},
#  "処理":["VRAM の指定があればその空きで、無ければ RAM の空きで推論の必要量を比べる","遅延は実測の 1 ステップ秒数がある時だけ比べる（推定しない）","学習は hardware.check_fits で判定する"],
#  "引数":{"cfg":"設定","quant":"水準","limits":"_limits の結果","seconds_per_step":"実測の 1 ステップの秒数（None なら未測定）","enforced":"上限を強制するか"},
#  "戻り値":{"estimate":"各資源の値と種別、fits・reasons"}}
def _evaluate(cfg, quant, limits, seconds_per_step, enforced):
    need = inference_bytes(cfg, quant)
    reasons = []
    where, avail = ("VRAM", limits["vram"]) if limits["vram"] else ("RAM", limits["ram"])
    if avail is not None and need > avail * MARGIN:
        reasons.append(f"推論に約 {need / user_profile.GB:.3f} GiB 要る見込みですが、{where} の上限 {avail / user_profile.GB:.3f} GiB の {int(MARGIN * 100)}% に収まりません（概算）")
    est = {"inference_bytes": _entry(need, ESTIMATED), "train_bytes": _entry(hardware.estimate_train_bytes(cfg), ESTIMATED)}
    if seconds_per_step is None:
        est["latency_ms"] = _entry("未測定", ESTIMATED)
    else:
        total = timing.estimate_total(seconds_per_step, 1)["total_seconds"] * 1000
        est["latency_ms"] = _entry(total, MEASURED)
        if limits["latency_ms"] is not None and total > limits["latency_ms"]:
            reasons.append(f"実測の遅延 {total:.0f} ms が目標 {limits['latency_ms']:.0f} ms を超えます")
    if enforced and avail is not None:
        est["limit_bytes"] = _entry(avail, GUARANTEED)  # 強制する上限だけが保証値になる
    return {"estimate": est, "fits": not reasons, "reasons": reasons}


# {"責務":{"find_alternatives":"収まらない時の代替案を、小さい recipe・量子化・短い文脈の順に探す"},
#  "処理":["入る小さいプリセット（hardware.alternatives）を、元より小さいものだけ並べる","水準を fp16・int8・q4_0 と下げて収まるものを並べる","文脈を半分ずつ縮めて収まるものを並べる"],
#  "引数":{"cfg":"元の設定","quant":"元の水準","limits":"上限","seconds_per_step":"実測秒数または None"},
#  "戻り値":{"alternatives":"kind・change・fits・estimate を持つ辞書の列（収まるものだけ）"},
#  "補足":"設定は書き換えず、変更の内容だけを返す。品質への影響は評価で確かめる必要がある"}
def find_alternatives(cfg, quant, limits, seconds_per_step=None):
    import presets
    found = []
    hw = {"ram_bytes": limits["ram"], "vram_bytes": limits["vram"] or 0}
    base = hardware.estimate_train_bytes(cfg)
    for pid in hardware.alternatives(cfg, hw):
        preset = next(p for p in presets.PRESETS if p["id"] == pid)
        c = dict(cfg, **preset["settings"])
        if hardware.estimate_train_bytes(c) >= base:
            continue
        ev = _evaluate(c, quant, limits, seconds_per_step, False)
        if ev["fits"]:
            found.append({"kind": "smaller_recipe", "change": {"preset": pid}, **ev})
    order = list(BYTES_PER_WEIGHT)
    for q in order[order.index(quant) + 1:]:
        ev = _evaluate(cfg, q, limits, seconds_per_step, False)
        if ev["fits"]:
            found.append({"kind": "quantize", "change": {"quant": q}, **ev})
    ctx = int(cfg.get("context", 64)) // 2
    while ctx >= MIN_CONTEXT:
        ev = _evaluate(dict(cfg, context=ctx), quant, limits, seconds_per_step, False)
        if ev["fits"]:
            found.append({"kind": "shorter_context", "change": {"context": ctx}, **ev})
            break
        ctx //= 2
    return found


# {"責務":{"resolve_plan":"target と設定から Resolved Plan を作る（op: budget_plan）。設定は勝手に変えない"},
#  "処理":["target を検査して上限を取り出す","元の設定と水準で見積もり、収まるか判定する","学習が収まるかを hardware.check_fits で調べる","収まらない時だけ代替案を並べる"],
#  "引数":{"req":"target（ram_bytes・vram_bytes・first_response_ms・enforced）・settings（設定の辞書）・quant（既定 fp32）・seconds_per_step（実測、省略可）"},
#  "戻り値":{"plan":"settings・quant・estimate・fits・reasons","train_fits":"学習が収まるか","alternatives":"代替案の列（収まる時は空）","notes":"推定・実測・保証の区別の注記"},
#  "エラー":"target・settings・quant の誤りは ValueError"}
def resolve_plan(req):
    target = req.get("target", {})
    limits = _limits(target)
    cfg = req.get("settings", {})
    if not isinstance(cfg, dict):
        raise ValueError("settings は辞書にしてください")
    quant = req.get("quant", "fp32")
    enforced = bool(target.get("enforced"))
    sps = req.get("seconds_per_step")
    ev = _evaluate(cfg, quant, limits, sps, enforced)
    hw = {"ram_bytes": limits["ram"], "vram_bytes": limits["vram"] or 0}
    train_ok, train_reason = hardware.check_fits(cfg, hw, MARGIN, "gpu" if limits["vram"] else "cpu")
    alts = [] if ev["fits"] else find_alternatives(cfg, quant, limits, sps)
    notes = ["estimated は概算の式による値で、保証ではありません", "measured は実際に測った値で、環境が違えば変わります",
             "guaranteed_limit は利用者が強制を宣言した上限だけです"]
    return {"plan": {"settings": dict(cfg), "quant": quant, **ev}, "train_fits": train_ok, "train_reason": train_reason,
            "alternatives": alts, "notes": notes}
