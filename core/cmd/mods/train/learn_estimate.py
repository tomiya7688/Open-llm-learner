# 学習前の見積もり（U1301）。学習を始める前に、この PC の RAM・VRAM・空きストレージに収まるかと、目安の時間を示す。
# 資源の値は hardware.detect の結果（user_profile の検出）をそのまま受け取る。新しい検出は作らない。
# 見積もりはすべて推定であり、実測値ではない。収まらない時は、入る小さい学習規則（presets.RULES）を勧める。
import hardware
import presets

# 推定の仮定値。実測ではない。1 秒あたりの計算量（FLOPS）の目安
CPU_FLOPS_PER_SEC = 5e10
GPU_FLOPS_PER_SEC = 5e12
# 保存する重みの複製数の目安（重みと再開用の複製。推定）
STORAGE_COPIES = 2
# 重みの 1 要素あたりのバイト数（float32）
BYTES_PER_PARAM = 4
# 使ってよい資源の割合の既定（hardware.check_fits と同じ 0.8）
DEFAULT_MARGIN = 0.8
# 学習設定の既定（hardware の既定と同じ）
DEFAULT_STEPS = 1000
DEFAULT_BATCH = 16
DEFAULT_CONTEXT = 64
# 見積もりの注記。返り値の note に必ず入れる
ESTIMATE_NOTE = "この見積もりは推定であり、実測値ではありません。"
# 判定の悪さの順（大きいほど収まらない）
_SEVERITY = {"fits": 0, "boundary": 1, "not_fits": 2}
# 画面の文言に使う資源の名前
_LABELS = {"ram_bytes": "RAM", "vram_bytes": "VRAM", "storage_bytes": "空きストレージ"}


# {"責務":{"_find_rule":"規則の id から presets.RULES の一つを返す（U1301）"},
#  "処理":["RULES を順に見て、id が一致するものを返す"],
#  "引数":{"rule_id":"規則の id（文字列）"},
#  "戻り値":{"rule":"規則の辞書（id・purpose・settings）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"id が無い時"}}
def _find_rule(rule_id):
    for r in presets.RULES:
        if r["id"] == rule_id:
            return r
    raise ValueError(f"学習規則の id が見つかりません: {rule_id}")


# {"責務":{"_apply_rule":"学習設定に規則の設定を重ねた新しい辞書を返す。元の辞書は変えない（U1301）"},
#  "処理":["cfg を複製する","規則が無ければ複製をそのまま返す","規則があれば、その settings で上書きする"],
#  "引数":{"cfg":"学習設定（規模）","rule":"規則の辞書、または None"},
#  "戻り値":{"merged":"重ねた後の学習設定の新しい辞書"},
#  "副作用":{"ファイル":"なし"}}
def _apply_rule(cfg, rule):
    merged = dict(cfg)
    if rule is not None:
        merged.update(rule["settings"])
    return merged


# {"責務":{"_target":"学習が使う機器を決める（cpu・gpu・unknown）（U1301）"},
#  "処理":["device が cpu なら cpu","VRAM の値が取れない（None）なら unknown（安全側で止める）","device が gpu か、VRAM が 0 より大きい時は gpu","それ以外は cpu"],
#  "引数":{"cfg":"学習設定（device を見る）","hw":"検出の結果の形（vram_bytes を見る）"},
#  "戻り値":{"target":"cpu・gpu・unknown のいずれか"},
#  "副作用":{"ファイル":"なし"}}
def _target(cfg, hw):
    device = cfg.get("device")
    if device == "cpu":
        return "cpu"
    vram = hw.get("vram_bytes", 0)
    if vram is None:  # 読めない時は安全側に倒す
        return "unknown"
    if device == "gpu" or vram > 0:
        return "gpu"
    return "cpu"


# {"責務":{"_judge":"必要量と利用可能量から、収まる・境界・収まらないを判定する（U1301）"},
#  "処理":["必要量が 0 以下なら、その資源は要らないので収まる","利用可能量が読めない（None・bool・数でない）なら収まらない","上限 = 利用可能量 × margin とし、必要量が小さければ収まる・等しければ境界・大きければ収まらない"],
#  "引数":{"need":"必要量（バイト）","avail":"利用可能量（バイト）。読めない時は None","margin":"使ってよい割合"},
#  "戻り値":{"verdict":"fits・boundary・not_fits のいずれか"},
#  "副作用":{"ファイル":"なし"}}
def _judge(need, avail, margin):
    if need <= 0:  # 要らない資源は収まる扱い
        return "fits"
    if avail is None or isinstance(avail, bool) or not isinstance(avail, (int, float)):
        return "not_fits"  # 読めない時は安全側で収まらない
    limit = avail * margin
    if need < limit:
        return "fits"
    if need == limit:  # ちょうど上限に並ぶ。収まるが余裕は無い
        return "boundary"
    return "not_fits"


# {"責務":{"_format_time":"秒数を日本語の目安の時間にする（U1301）"},
#  "処理":["60 秒未満は「1 分未満」","60 分未満は分の整数","48 時間未満は時間（小数 1 桁）","それ以上は日（小数 1 桁）"],
#  "引数":{"seconds":"秒数（推定値）"},
#  "戻り値":{"text":"「約 N 分」などの文字列（推定である旨は含まない）"},
#  "副作用":{"ファイル":"なし"}}
def _format_time(seconds):
    if seconds < 60:
        return "1 分未満"
    minutes = seconds / 60
    if minutes < 60:
        return f"約 {round(minutes)} 分"
    hours = minutes / 60
    if hours < 48:
        return f"約 {hours:.1f} 時間"
    return f"約 {hours / 24:.1f} 日"


# {"責務":{"_evaluate":"一つの学習設定について、必要な RAM・VRAM・ストレージ、収まるか、目安の時間を推定する（U1301）"},
#  "処理":["機器を _target で決め、CPU なら RAM、GPU なら VRAM に学習の概算を当てる（ストレージは重みの複製の概算）","利用可能量と比べて、資源ごとに判定し、一番悪いものを全体の判定にする","1 ステップの計算量（6 × パラメータ数 × batch × context）と steps・機器の仮定値から時間を求める"],
#  "引数":{"cfg":"学習設定（規模と規則を重ねた後）","hw":"検出の結果の形（ram_bytes・vram_bytes・storage_free_bytes）","margin":"使ってよい割合"},
#  "戻り値":{"ev":"target・need・avail・checks・verdict・seconds を含む辞書（すべて推定）"},
#  "副作用":{"ファイル":"なし"}}
def _evaluate(cfg, hw, margin):
    target = _target(cfg, hw)
    mem = hardware.estimate_train_bytes(cfg)  # 学習の概算のバイト数（推定）
    params = hardware._param_count(cfg)  # パラメータ数（概算）
    storage_need = params * BYTES_PER_PARAM * STORAGE_COPIES
    if target == "gpu":  # 重みは VRAM に載る
        ram_need, vram_need = 0, mem
    elif target == "cpu":  # 重みは RAM に載る
        ram_need, vram_need = mem, 0
    else:  # 機器が決まらない時は両方を見る（VRAM が読めないので収まらない）
        ram_need, vram_need = mem, mem
    need = {"ram_bytes": ram_need, "vram_bytes": vram_need, "storage_bytes": storage_need}
    avail = {"ram_bytes": hw.get("ram_bytes"), "vram_bytes": hw.get("vram_bytes"),
             "storage_bytes": hw.get("storage_free_bytes")}
    checks = {k: _judge(need[k], avail[k], margin) for k in need}
    verdict = max(checks.values(), key=lambda v: _SEVERITY[v])
    steps = int(cfg.get("steps", DEFAULT_STEPS))
    batch = int(cfg.get("batch_size", DEFAULT_BATCH))
    context = int(cfg.get("context", DEFAULT_CONTEXT))
    rate = GPU_FLOPS_PER_SEC if target == "gpu" else CPU_FLOPS_PER_SEC  # 仮定値（推定）
    seconds = steps * 6 * params * batch * context / rate
    return {"target": target, "need": need, "avail": avail, "checks": checks,
            "verdict": verdict, "seconds": seconds, "mem": mem}


# {"責務":{"_recommend":"収まらない時に、要求より必要量の小さい規則のうち収まるものを一つ選ぶ（U1301）"},
#  "処理":["RULES の各規則を重ねた学習設定の必要量を求める","要求より必要量が小さく、見積もりで収まる規則だけを候補にする","候補の中で必要量が一番大きいもの（要求に一番近いもの）を選ぶ"],
#  "引数":{"base":"規模の学習設定（規則を重ねる前）","requested_mem":"要求の必要量（バイト）","hw":"検出の結果の形","margin":"使ってよい割合"},
#  "戻り値":{"rule_id":"勧める規則の id。無ければ None"},
#  "副作用":{"ファイル":"なし"}}
def _recommend(base, requested_mem, hw, margin):
    best = None  # (必要量, id)
    for r in presets.RULES:
        cfg = _apply_rule(base, r)
        mem = hardware.estimate_train_bytes(cfg)
        if mem >= requested_mem:  # 小さい規則だけを勧める
            continue
        if _evaluate(cfg, hw, margin)["verdict"] == "not_fits":
            continue
        if best is None or mem > best[0]:
            best = (mem, r["id"])
    return best[1] if best else None


# {"責務":{"_reason":"判定の結果を日本語の一文にまとめる。推定であることを必ず含める（U1301）"},
#  "処理":["収まる・境界・収まらないの文を作る","収まらない時は、勧める規則か、規則では直せない（ストレージ）旨を足す","目安の時間を足す"],
#  "引数":{"ev":"_evaluate の結果","recommended":"勧める規則の id または None","time_text":"目安の時間の文字列"},
#  "戻り値":{"text":"説明の文字列（すべて推定と明記）"},
#  "副作用":{"ファイル":"なし"}}
def _reason(ev, recommended, time_text):
    verdict = ev["verdict"]
    if ev["target"] == "unknown":
        head = "VRAM の値が取れないため、安全側で収まらないとします（推定）。"
    elif verdict == "fits":
        head = "この PC に収まる見込みです（推定）。"
    elif verdict == "boundary":
        head = "この PC の上限にちょうど並ぶため、収まりますが余裕はありません（推定）。"
    else:
        short = [_LABELS[k] for k in ("ram_bytes", "vram_bytes", "storage_bytes")
                 if ev["checks"][k] == "not_fits"]
        head = f"{'、'.join(short)} が足りないか値が取れないため、収まらない見込みです（推定）。"
    parts = [head]
    if verdict == "not_fits" and ev["target"] != "unknown":
        if recommended:
            parts.append(f"小さい規則「{recommended}」なら収まる見込みです（推定）。")
        elif ev["checks"]["storage_bytes"] == "not_fits":
            parts.append("空きストレージは規則を変えても減らないため、保存先の空きを増やすか、規模の小さいプリセットにしてください（推定）。")
        else:
            parts.append("小さい規則でも収まらない見込みのため、規模の小さいプリセットにしてください（推定）。")
    parts.append(f"目安の時間は{time_text}です（推定）。")
    return "".join(parts)


# {"責務":{"estimate_learn":"学習の要求（規模・規則）と資源の値から、この PC に収まるか・必要な資源・目安の時間・勧める規則を推定して返す（U1301）。見積もりは推定であり、実測値ではない"},
#  "処理":["規則の id があれば RULES から引き、規模の設定に重ねる","_evaluate で資源ごとの判定と目安の時間を求める","収まらない時は _recommend で小さい規則を一つ勧める","_reason で日本語の説明を作る"],
#  "引数":{"req":"{\"cfg\": 学習設定（規模。省略可）, \"rule\": 規則の id（省略可）}",
#          "hw":"検出の結果の形（ram_bytes・vram_bytes・storage_free_bytes）。読めない値は None。hardware.detect の戻り値をそのまま渡せる",
#          "margin":"使ってよい資源の割合（既定 0.8）。境界の試験では 0.5 などを使う"},
#  "戻り値":{"result":"verdict（fits・boundary・not_fits）、fits（bool。boundary も True）、target（cpu・gpu・unknown）、rule、need と avail（ram_bytes・vram_bytes・storage_bytes）、checks（資源ごとの判定）、seconds と time_text（目安の時間）、recommended_rule（無ければ None）、reason（日本語の説明）、note（推定の注記）、estimate（常に True）"},
#  "副作用":{"ファイル":"なし。資源は読まず、渡された値だけを使う"},
#  "エラー":{"ValueError":"req が辞書でない・cfg が辞書でない・規則の id が無い時","補足":"資源の値が None や読めない時は例外にせず、安全側で収まらないと返す"}}
def estimate_learn(req, hw, margin=DEFAULT_MARGIN):
    if not isinstance(req, dict):
        raise ValueError("req は辞書にしてください")
    base = req.get("cfg") or {}
    if not isinstance(base, dict):
        raise ValueError("cfg は辞書にしてください")
    hw = hw or {}  # 検出そのものが無い時は、すべて読めない扱い
    rule_id = req.get("rule")
    rule = _find_rule(rule_id) if rule_id else None
    cfg = _apply_rule(base, rule)
    ev = _evaluate(cfg, hw, margin)
    recommended = None
    if ev["verdict"] == "not_fits" and ev["target"] != "unknown":
        recommended = _recommend(base, ev["mem"], hw, margin)
    time_text = _format_time(ev["seconds"])
    return {
        "verdict": ev["verdict"],
        "fits": ev["verdict"] != "not_fits",
        "target": ev["target"],
        "rule": rule_id,
        "need": ev["need"],
        "avail": ev["avail"],
        "checks": ev["checks"],
        "seconds": ev["seconds"],
        "time_text": time_text,
        "recommended_rule": recommended,
        "reason": _reason(ev, recommended, time_text),
        "note": ESTIMATE_NOTE,
        "estimate": True,
    }
