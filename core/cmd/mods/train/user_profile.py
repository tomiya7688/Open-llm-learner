# 類型の既定の選択（U422）。機器の判定から類型 A〜I を選び、資源の既定の値を返し、利用者の上書きを検査する。
# {"責務":{"module":"類型を選ぶ規則、類型ごとの既定の値、上書きの範囲検査と警告"},
#  "処理":["select_type: 機器・ストレージ・意図から類型を選ぶ","defaults_for: 類型の割合を threads・ram_limit_mb に直す","apply_overrides: 上書きを検査して警告を付ける","profile_defaults: 上をまとめる（op の本体）"],
#  "副作用":{"ファイル":"profile_defaults の storage_path の空きを読むだけ"}}
import math
import shutil

GB = 2**30
VRAM_A_GB = 12  # 類型 A の VRAM の下限。設計上の初期値で実機の確認は未確定
RAM_LOW_GB = 8  # 「RAM が少ない」の境界。初期値（未確定）
RAM_VERY_LOW_GB = 4  # 類型 C の RAM の境界。初期値（未確定）
STORAGE_C_GB = 50  # 類型 C のストレージ空きの下限。初期値（未確定）
INTENTS = ("none", "D", "E", "F", "G", "H")

# 類型ごとの既定（スレッド割合・nice・RAM 割合・pause）。設計書「2. 類型ごとの既定の値」の表と同じ
TABLE = {
    "A": (0.75, 0, 0.7, True), "B": (0.5, 5, 0.6, True), "C": (0.5, 10, 0.5, True),
    "D": (0.5, 10, 0.5, True), "E": (0.25, 10, 0.4, True), "F": (0.25, 5, 0.3, False),
    "G": (0.25, 19, 0.3, True), "H": (0.75, 0, 0.7, True), "I": (0.75, 5, 0.7, True),
}
BUSY_TYPES = ("D", "E", "F", "G")  # 他の作業と同居する類型。nice を 0 に下げると警告する


# {"責務":{"ProfileError":"意図・上書きの型や範囲の誤りを表す例外"}}
class ProfileError(ValueError):
    pass


# {"責務":{"select_type":"機器の判定から類型を選ぶ。資源の類型を決め、意図があれば D〜H で重ねる"},
#  "処理":["oversize なら I","VRAM 12 GB 以上なら A","VRAM が無く RAM 4 GB 未満でストレージ 50 GB 以上なら C","それ以外は B（RAM が読めない時も安全側で B）","意図が none 以外ならその類型にする。ただし I と C は重ねない"],
#  "引数":{"hw":"detect の結果の形","storage_free_bytes":"ストレージの空き（取れない時 None）","intent":"none か D〜H","oversize":"機器に入らない規模を利用者が指定したか"},
#  "戻り値":{"result":"type（最終）・resource_type（資源だけの類型）・reason を持つ辞書"},"エラー":{"ProfileError":"intent が不正"}}
def select_type(hw, storage_free_bytes, intent="none", oversize=False):
    if intent not in INTENTS:
        raise ProfileError(f"intent は {', '.join(INTENTS)} のどれかにしてください")
    vram, ram = hw.get("vram_bytes") or 0, hw.get("ram_bytes")
    if oversize:
        base, why = "I", "利用者が機器に入らない規模を指定"
    elif vram >= VRAM_A_GB * GB:
        base, why = "A", f"VRAM が {VRAM_A_GB} GB 以上"
    elif vram == 0 and ram is not None and ram < RAM_VERY_LOW_GB * GB and (storage_free_bytes or 0) >= STORAGE_C_GB * GB:
        base, why = "C", f"RAM が {RAM_VERY_LOW_GB} GB 未満でストレージの空きが {STORAGE_C_GB} GB 以上"
    else:
        base, why = "B", "小さい GPU か CPU のみ（RAM が読めない時を含む）"
    final = base if intent == "none" or base in ("C", "I") else intent
    return {"type": final, "resource_type": base, "reason": why + ("" if final == base else f"。意図 {intent} を重ねた")}


# {"責務":{"defaults_for":"類型の割合を、機器の値に直した既定にする"},
#  "処理":["threads = max(1, floor(コア数 × 割合))。コア数が不明なら 0","ram_limit_mb = floor(RAM × 割合 / 2^20)。RAM が不明なら 0"],
#  "引数":{"ptype":"類型 A〜I","hw":"detect の結果の形"},"戻り値":{"result":"threads・nice・ram_limit_mb・pause の辞書"}}
def defaults_for(ptype, hw):
    t_ratio, nice, r_ratio, pause = TABLE[ptype]
    cores, ram = hw.get("cores"), hw.get("ram_bytes")
    return {"threads": max(1, math.floor(cores * t_ratio)) if cores else 0, "nice": nice,
            "ram_limit_mb": math.floor(ram * r_ratio / 2**20) if ram else 0, "pause": pause}


# {"責務":{"_is_int":"真偽値を除いた整数かを調べる"},"引数":{"v":"値"},"戻り値":{"ok":"整数なら True"}}
def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


# {"責務":{"apply_overrides":"利用者の上書きを検査して既定へ重ねる。範囲外の型・値は拒否し、危ない値は警告を付ける"},
#  "処理":["未知のキーを拒否する","threads: 0 以上の整数。コア数以上は警告","nice: 0〜19 の整数。D・E・F・G で 0 は警告","ram_limit_mb: 0 以上の整数。0 または利用可能 RAM の 90% 超は警告","pause: 真偽値。H・D で無効は警告"],
#  "引数":{"values":"既定の辞書","over":"上書きの辞書（None 可）","ptype":"最終の類型","hw":"detect の結果の形"},
#  "戻り値":{"result":"(上書き後の辞書, 警告の一覧)"},"エラー":{"ProfileError":"型・範囲・キーの誤り"}}
def apply_overrides(values, over, ptype, hw):
    out, warnings = dict(values), []
    over = over or {}
    if not isinstance(over, dict):
        raise ProfileError("overrides はオブジェクトにしてください")
    unknown = sorted(set(over) - set(values))
    if unknown:
        raise ProfileError("overrides に未知のキーがあります: " + ", ".join(unknown))
    cores, ram = hw.get("cores"), hw.get("ram_bytes")
    if "threads" in over:
        v = over["threads"]
        if not _is_int(v) or v < 0:
            raise ProfileError("threads は 0 以上の整数にしてください（0 は変えない）")
        if cores and v >= cores:
            warnings.append(f"threads がコア数 {cores} 以上です。他の作業が遅くなります")
        out["threads"] = v
    if "nice" in over:
        v = over["nice"]
        if not _is_int(v) or not 0 <= v <= 19:
            raise ProfileError("nice は 0〜19 の整数にしてください")
        if v == 0 and ptype in BUSY_TYPES:
            warnings.append(f"類型 {ptype} で nice を 0 にすると、他の作業を妨げます")
        out["nice"] = v
    if "ram_limit_mb" in over:
        v = over["ram_limit_mb"]
        if not _is_int(v) or v < 0:
            raise ProfileError("ram_limit_mb は 0 以上の整数にしてください（0 は無制限）")
        if v == 0:
            warnings.append("ram_limit_mb が 0（無制限）です")
        elif ram and v * 2**20 > ram * 0.9:
            warnings.append("ram_limit_mb が利用可能 RAM の 90% を超えています")
        out["ram_limit_mb"] = v
    if "pause" in over:
        v = over["pause"]
        if not isinstance(v, bool):
            raise ProfileError("pause は真偽値にしてください")
        if not v and ptype in ("H", "D"):
            warnings.append(f"類型 {ptype} で pause を無効にすると、止めて再開できません")
        out["pause"] = v
    return out, warnings


# {"責務":{"profile_defaults":"類型を選び、既定と上書きの結果を返す（op: profile_defaults の本体）"},
#  "引数":{"req":"intent（必須）・oversize・overrides・storage_path（空きを読む場所）","hw":"機器情報（省略時は detect）","storage_free_bytes":"試験用に空きを直接渡す（省略時は storage_path から）"},
#  "戻り値":{"result":"type・resource_type・reason・defaults・effective・warnings・hardware"},
#  "副作用":{"ファイル":"storage_path の空きを読むだけ"},"エラー":{"ProfileError":"入力の誤り"}}
def profile_defaults(req, hw=None, storage_free_bytes=None):
    intent = req.get("intent")
    if not isinstance(intent, str):
        raise ProfileError("intent を文字列で指定してください（none か D〜H）")
    oversize = req.get("oversize", False)
    if not isinstance(oversize, bool):
        raise ProfileError("oversize は真偽値にしてください")
    if hw is None:
        import hardware
        hw = hardware.detect()
    if storage_free_bytes is None:
        path = req.get("storage_path", "")
        if path:
            try:
                storage_free_bytes = shutil.disk_usage(path).free
            except OSError:
                storage_free_bytes = None  # 取れない時は C を選ばない
    sel = select_type(hw, storage_free_bytes, intent, oversize)
    base = defaults_for(sel["type"], hw)
    eff, warnings = apply_overrides(base, req.get("overrides"), sel["type"], hw)
    if sel["type"] in ("C", "I"):
        warnings.append("退避は既定で無効です。入らない時は spill_check で有効化を確認してください")
    return dict(sel, defaults=base, effective=eff, warnings=warnings, hardware=hw)
