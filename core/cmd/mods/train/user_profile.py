# 類型の既定の選択（U422）。機器の判定から類型 A〜I を選び、資源の既定の値を返し、利用者の上書きを検査する。
# {"責務":{"module":"類型を選ぶ規則、類型ごとの既定の値、上書きの範囲検査と警告"},
#  "処理":["select_type: 機器・ストレージ・意図から類型を選ぶ","defaults_for: 類型の割合を threads・ram_limit_mb に直す","overlay_types: 利用者が選んだ L・M・N を厳しい側の値で重ねる（U464）","apply_overrides: 上書きを検査して警告を付ける","profile_defaults: 上をまとめる（op の本体）"],
#  "副作用":{"ファイル":"profile_defaults の storage_path の空きを読むだけ"}}
import math
import platform
import re
import shutil
import subprocess

import resources

GB = 2**30
VRAM_A_GB = 12  # 類型 A の VRAM の下限。設計で確定。根拠は docs/design/user-profiles.md。実機での検証は別項目
RAM_LOW_GB = 8  # 「RAM が少ない」の境界。設計で確定。根拠は同じ設計書。実機での検証は別項目
RAM_VERY_LOW_GB = 4  # 類型 C の RAM の境界。設計で確定。根拠は同じ設計書。実機での検証は別項目
STORAGE_C_GB = 50  # 類型 C のストレージ空きの下限。設計で確定。根拠は同じ設計書。実機での検証は別項目
INTENTS = ("none", "D", "E", "F", "G", "H")

# 類型ごとの既定（スレッド割合・nice・RAM 割合・pause）。設計書「2. 類型ごとの既定の値」の表と同じ
TABLE = {
    "A": (0.75, 0, 0.7, True), "B": (0.5, 5, 0.6, True), "C": (0.5, 10, 0.5, True),
    "D": (0.5, 10, 0.5, True), "E": (0.25, 10, 0.4, True), "F": (0.25, 5, 0.3, False),
    "G": (0.25, 19, 0.3, True), "H": (0.75, 0, 0.7, True), "I": (0.75, 5, 0.7, True),
}
BUSY_TYPES = ("D", "E", "F", "G")  # 他の作業と同居する類型。nice を 0 に下げると警告する
OVERLAY_TYPES = ("L", "M", "N")  # 利用者が選ぶ重ねる型（U464）。J・K・O は機器から判定する（profile_detect.py）
DETECT_TYPES = ("J", "K", "O")  # 機器から検知する型（U504）。検知が真の時だけ重ねる
# 検知した型の値（threads 割合・nice・RAM 割合・pause）。設計書「類型の追加 J〜O」の表と同じ。
# K の RAM は設計書に値が無いので、C と同じ 0.5 とした（初期値・未確定）。O は C の値
DETECT_ROWS = {"J": (0.25, 10, 0.3, True), "K": (0.25, 10, 0.5, True), "O": (0.5, 10, 0.5, True)}
SPILL_FRACTION = 0.5  # 退避の上限として提案する空きの割合（初期値・未確定）
# 重ねる型の値（スレッド割合・nice・RAM 割合・pause の組）。設計書「類型の追加 J〜O」の表と同じ。
# L は推論のみ、M は夜（H の値）と昼（F の値）、N は既定の値を変えない（取得の再開は別の作業）
OVERLAY_ROWS = {"L": [(0.25, 5, 0.3, False)],
                "M": [(0.75, 0, 0.7, True), (0.25, 5, 0.3, False)],
                "N": []}


# {"責務":{"ProfileError":"意図・上書きの型や範囲の誤りを表す例外"}}
class ProfileError(ValueError):
    pass


# {"責務":{"select_type":"機器の判定から類型を選ぶ。資源の類型を決め、意図があれば D〜H で重ねる"},
#  "処理":["oversize なら I","VRAM 12 GB 以上なら A","VRAM が無く RAM 4 GB 未満でストレージ 50 GB 以上なら C","VRAM 12 GB 未満で RAM が RAM_LOW_GB（8 GB）以上なら B（規則 2。理由の文で区別する）","それ以外は B（規則 3。RAM が読めない時も安全側で B）","意図が none 以外ならその類型にする。ただし I と C は重ねない"],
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
    elif ram is not None and ram >= RAM_LOW_GB * GB:
        # 規則 2: VRAM は 12 GB 未満だが RAM は 8 GB 以上（類型は B の拡張）
        base, why = "B", f"VRAM が {VRAM_A_GB} GB 未満で RAM が {RAM_LOW_GB} GB 以上（規則 2）"
    else:
        # 規則 3: RAM が 8 GB 未満、または RAM が読めない（安全側で B）
        base, why = "B", f"RAM が {RAM_LOW_GB} GB 未満、または RAM が読めない（規則 3。安全側で B）"
    final = base if intent == "none" or base in ("C", "I") else intent
    return {"type": final, "resource_type": base, "reason": why + ("" if final == base else f"。意図 {intent} を重ねた")}


# {"責務":{"_values_of":"割合の組（スレッド割合・nice・RAM 割合・pause）を、機器の値に直した既定にする（defaults_for と overlay_types で共用）"},
#  "処理":["threads = max(1, floor(コア数 × 割合))。コア数が不明なら 0","ram_limit_mb = floor(RAM × 割合 / 2^20)。RAM が不明なら 0"],
#  "引数":{"row":"割合の組の 4 要素の列","hw":"detect の結果の形"},"戻り値":{"result":"threads・nice・ram_limit_mb・pause の辞書"}}
def _values_of(row, hw):
    t_ratio, nice, r_ratio, pause = row
    cores, ram = hw.get("cores"), hw.get("ram_bytes")
    return {"threads": max(1, math.floor(cores * t_ratio)) if cores else 0, "nice": nice,
            "ram_limit_mb": math.floor(ram * r_ratio / 2**20) if ram else 0, "pause": pause}


# {"責務":{"defaults_for":"類型の割合を、機器の値に直した既定にする"},
#  "処理":["類型の割合の組を TABLE から引き、_values_of で機器の値に直す"],
#  "引数":{"ptype":"類型 A〜I","hw":"detect の結果の形"},"戻り値":{"result":"threads・nice・ram_limit_mb・pause の辞書"}}
def defaults_for(ptype, hw):
    return _values_of(TABLE[ptype], hw)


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


# {"責務":{"combine_strict":"複数の値の組から、厳しい側の値を採る。threads・ram_limit_mb は 0 を除いた最小、nice は最大、pause は一つでも有効なら有効"},
#  "処理":["threads と ram_limit_mb: 0 より大きい値の最小（全部 0 なら 0）","nice: 最大","pause: 一つでも True なら True"],
#  "引数":{"value_sets":"threads・nice・ram_limit_mb・pause を持つ辞書の一覧（空でないこと）"},
#  "戻り値":{"result":"合成した値の辞書"},"エラー":{"ValueError":"一覧が空の時"},
#  "補足":["0 は『取れない』か『無制限』を表すので、厳しい側の判定には使わない"]}
def combine_strict(value_sets):
    if not value_sets:
        raise ValueError("合成する値が一つもありません")

    def smallest_positive(key):
        # 0（取れない・無制限）を除いた最小。全部 0 なら 0
        vals = [v[key] for v in value_sets if v[key] > 0]
        return min(vals) if vals else 0

    return {"threads": smallest_positive("threads"),
            "nice": max(v["nice"] for v in value_sets),
            "ram_limit_mb": smallest_positive("ram_limit_mb"),
            "pause": any(v["pause"] for v in value_sets)}


# {"責務":{"_check_types":"重ねる型の一覧の形と中身（L・M・N・重複なし）を検査する"},
#  "引数":{"types":"利用者が選んだ型の一覧"},"戻り値":{"ok":"検査に通れば None"},
#  "エラー":{"ProfileError":"一覧でない・文字列でない・未知の型・重複の時"}}
def _check_types(types):
    if not isinstance(types, list) or not all(isinstance(t, str) for t in types):
        raise ProfileError("profile_types は文字列の配列にしてください")
    if len(set(types)) != len(types):
        raise ProfileError("profile_types に同じ型が重複しています")
    unknown = [t for t in types if t not in OVERLAY_TYPES]
    if unknown:
        raise ProfileError("profile_types は L・M・N のいずれかにしてください: " + ", ".join(unknown))


# {"責務":{"overlay_types":"利用者が選んだ型（L・M・N）を基の既定の値に重ね、厳しい側の値と型の名前と注記を返す"},
#  "処理":["_check_types で一覧を検査する","型が無ければ基の値と類型をそのまま返す","L が有れば基の値（学習の設定）を使わず、L と M の昼の値を合成する","L が無ければ基の値と各型の値を合成する","型の名前は、L が無ければ基の類型に重ねた型を続け、L が有れば L・M・N の順で並べる"],
#  "引数":{"base":"基の既定の値（threads・nice・ram_limit_mb・pause）","base_type":"基の類型（A〜I）","types":"利用者が選んだ型の一覧（L・M・N）","hw":"機器情報（detect の形）"},
#  "戻り値":{"result":"(値の辞書, 型の名前, 注記の一覧)"},
#  "エラー":{"ProfileError":"型の一覧の形・未知の型・重複の誤り"},
#  "補足":["N は値を変えない。取得の再開は別の作業（未確定）","M の夜と昼は厳しい側で一つに合成する。時間帯による切り替えは未確定"]}
def overlay_types(base, base_type, types, hw):
    _check_types(types)
    chosen = [t for t in OVERLAY_TYPES if t in types]
    if not chosen:
        return dict(base), base_type, []
    notes = []
    if "L" in chosen:
        # 推論のみでは学習の設定を使わないので、基の値と M の夜の値は使わない
        rows = [OVERLAY_ROWS["L"][0]] + ([OVERLAY_ROWS["M"][1]] if "M" in chosen else [])
        values = [_values_of(r, hw) for r in rows]
        name = "".join(chosen)
        notes.append(f"推論のみ（L）のため、基の類型 {base_type} の学習の設定は使いません")
    else:
        values = [base] + [_values_of(r, hw) for t in chosen for r in OVERLAY_ROWS[t]]
        name = base_type + "".join(chosen)
    if "M" in chosen:
        notes.append("夜と昼の値は厳しい側で一つに合成しました（時間帯による切り替えは未確定）")
    if "N" in chosen:
        notes.append("不安定な回線（N）では既定の値を変えません（取得の再開は未確定）")
    return combine_strict(values), name, notes


# {"責務":{"read_free_bytes":"storage_path のストレージの空きバイト数を shutil.disk_usage で読む（U505）。読めない時は None"},
#  "引数":{"path":"空きを読む場所（空文字なら読まない）"},"戻り値":{"free":"空きバイト数、または None"},"副作用":{"ファイル":"読むだけ"}}
def read_free_bytes(path):
    if not path or not isinstance(path, str):
        return None
    try:
        return shutil.disk_usage(path).free
    except (OSError, ValueError):
        return None


# {"責務":{"spill_default":"ストレージの空きから、退避先の既定の提案を決める（U505）。自動では有効にしない"},
#  "処理":["空きが読めない（None）なら提案しない（安全側）","空きが STORAGE_C_GB 未満なら提案しない","それ以外は、上限の提案を空きの SPILL_FRACTION 倍にする"],
#  "引数":{"free_bytes":"ストレージの空き（None は読めなかった）"},
#  "戻り値":{"spill":"suggest（bool）・limit_bytes（提案しない時は 0）・reason"},
#  "補足":"spill_dir と spill_limit_bytes の既定（無効）は変えない。利用者が有効にする時の目安にする"}
def spill_default(free_bytes):
    if isinstance(free_bytes, bool) or not isinstance(free_bytes, int):
        return {"suggest": False, "limit_bytes": 0, "reason": "ストレージの空きが読めないため、退避は提案しません"}
    if free_bytes < STORAGE_C_GB * GB:
        return {"suggest": False, "limit_bytes": 0, "reason": f"空きが {STORAGE_C_GB} GB 未満のため、退避は提案しません"}
    return {"suggest": True, "limit_bytes": int(free_bytes * SPILL_FRACTION),
            "reason": f"空きの {int(SPILL_FRACTION * 100)}% を上限の目安にします（有効にするのは利用者です）"}


# {"責務":{"detect_conditions":"J・K・O を profile_detect の関数で検知し、型ごとに真・偽・None（取れない）を返す（U504）"},
#  "処理":["各検知関数を呼ぶ。例外は None にする","O は path が空なら None"],
#  "引数":{"path":"O の判定に使う場所（storage_path か spill_dir）","fns":"検知関数の辞書（J・K・O。試験用に差し替える。省略時は profile_detect）"},
#  "戻り値":{"detected":"J・K・O をキーに持つ辞書（値は bool か None）"},"副作用":{"ファイル":"/run/utmp・/sys・/proc/mounts を読むだけ"}}
def detect_conditions(path="", fns=None):
    if fns is None:
        import profile_detect as pd
        fns = {"J": pd.detect_other_sessions, "K": pd.detect_on_battery,
               "O": (lambda: pd.detect_removable(path)) if path else (lambda: None)}
    out = {}
    for t in DETECT_TYPES:
        try:
            v = fns[t]()
        except Exception:  # 検知の失敗は、取れなかったものとして重ねない
            v = None
        out[t] = v if isinstance(v, bool) else None
    return out


# {"責務":{"overlay_detected":"検知で真になった J・K・O を、基の値に厳しい側で重ねる（U504）"},
#  "処理":["真の型だけを選ぶ（None・偽・不明なキーは無視）","無ければ基の値と型の名前をそのまま返す","基の値と各型の値を combine_strict で合成し、型の名前の後ろに J・K・O の順で足す"],
#  "引数":{"base":"基の値","type_name":"基の型の名前","detected":"J・K・O の検知結果（None なら重ねない）","hw":"機器情報"},
#  "戻り値":{"result":"(値の辞書, 型の名前, 注記の一覧)"}}
def overlay_detected(base, type_name, detected, hw):
    chosen = [t for t in DETECT_TYPES if isinstance(detected, dict) and detected.get(t) is True]
    if not chosen:
        return dict(base), type_name, []
    values = [base] + [_values_of(DETECT_ROWS[t], hw) for t in chosen]
    return combine_strict(values), type_name + "".join(chosen), [f"機器の検知で {t} を重ねました" for t in chosen]


# {"責務":{"profile_defaults":"類型を選び、重ねる型を重ね、既定と上書きの結果を返す（op: profile_defaults の本体）"},
#  "引数":{"req":"intent（必須）・oversize・profile_types（L・M・N の配列、省略可）・detect_profile（真なら J・K・O を機器から検知して重ねる。省略は偽）・overrides・storage_path（空きを読む場所）","hw":"機器情報（省略時は detect）","storage_free_bytes":"試験用に空きを直接渡す（省略時は storage_path から）","detected":"試験用に J・K・O の検知結果を直接渡す（省略時は detect_profile が真の時だけ検知）"},
#  "戻り値":{"result":"type（重ねた型を含む）・resource_type・reason・defaults・effective・warnings・hardware・spill・pause_file（pause が有効な時だけ既定の印のパス、無効は空文字）"},
#  "副作用":{"ファイル":"storage_path の空きを読むだけ"},"エラー":{"ProfileError":"入力の誤り（推論のみ L と学習の意図 D〜H は同時に指定できない）"}}
def profile_defaults(req, hw=None, storage_free_bytes=None, detected=None):
    intent = req.get("intent")
    if not isinstance(intent, str):
        raise ProfileError("intent を文字列で指定してください（none か D〜H）")
    oversize = req.get("oversize", False)
    if not isinstance(oversize, bool):
        raise ProfileError("oversize は真偽値にしてください")
    types = req.get("profile_types", [])
    _check_types(types)
    if "L" in types and intent != "none":
        raise ProfileError("推論のみ（L）と学習の意図（D〜H）は同時に指定できません")
    if hw is None:
        import hardware
        hw = hardware.detect()
    if storage_free_bytes is None:
        storage_free_bytes = read_free_bytes(req.get("storage_path", ""))  # 取れない時は None（C を選ばない）
    detect_flag = req.get("detect_profile", False)
    if not isinstance(detect_flag, bool):
        raise ProfileError("detect_profile は真偽値にしてください")
    if detected is None and detect_flag:
        detected = detect_conditions(req.get("storage_path", "") or req.get("spill_dir", ""))
    sel = select_type(hw, storage_free_bytes, intent, oversize)
    base = defaults_for(sel["type"], hw)
    merged, type_name, notes = overlay_types(base, sel["type"], types, hw)
    det_notes = []
    if "L" not in types:  # 推論のみ（L）は学習の設定を使わないので、検知の値も重ねない
        merged, type_name, det_notes = overlay_detected(merged, type_name, detected, hw)
    eff, warnings = apply_overrides(merged, req.get("overrides"), sel["type"], hw)
    if sel["type"] in ("C", "I") and "L" not in types:
        warnings.append("退避は既定で無効です。入らない時は spill_check で有効化を確認してください")
    warnings.extend(notes + det_notes)
    reason = sel["reason"] + ("" if type_name == sel["type"] else f"。重ねた型 {type_name}")
    # 一時停止が有効な時だけ、停止の印の既定の置き場所を割り当てる（U557）。無効なら空文字
    pause_file = resources.default_pause_file() if eff.get("pause") else ""
    return dict(sel, type=type_name, reason=reason, defaults=merged, effective=eff, warnings=warnings, hardware=hw,
               spill=spill_default(storage_free_bytes), pause_file=pause_file)


# {"責務":{"_run_cmd":"外部コマンドを引数の並びで 1 回呼び、成功（終了コード 0）した時だけ標準出力を返す。無い・失敗・時間切れは None"},
#  "処理":["shutil.which で実行ファイルが無ければ None","subprocess.run を 5 秒で打ち切って呼ぶ","終了コードが 0 以外、または例外なら None"],
#  "引数":{"args":"コマンドと引数の一覧（例: [\"sysctl\", \"-n\", \"hw.memsize\"]）"},
#  "戻り値":{"out":"標準出力の文字列、または None"},
#  "副作用":{"外部":"コマンドを 1 回呼ぶ（読むだけ）"}}
def _run_cmd(args):
    if not shutil.which(args[0]):
        return None
    try:
        done = subprocess.run(args, capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return done.stdout if done.returncode == 0 else None


# {"責務":{"_windows_memory":"Windows の RAM の総量と空き（利用可能）量を、GlobalMemoryStatusEx（標準ライブラリの ctypes）を 1 回呼んで読む。取れない時は (None, None)（U905）"},
#  "処理":["MEMORYSTATUSEX の構造体を作り、dwLength に大きさを入れる","call で GlobalMemoryStatusEx を 1 回呼ぶ（既定は kernel32 の実体）","呼出しが失敗（0）なら (None, None)","ullTotalPhys が 0 以下なら総量を None、ullAvailPhys が 0 以下なら空きを None にする","取れたものをバイトで返す"],
#  "引数":{"call":"構造体を受けて GlobalMemoryStatusEx を呼ぶ関数（試験で差し替える。省略時は kernel32 を使う。Windows 以外は例外になり (None, None)）"},
#  "戻り値":{"total":"RAM の総量（バイト）、または None","free":"RAM の空き（利用可能）量（バイト）、または None"},
#  "副作用":{"外部":"Windows の API を 1 回呼ぶ（読むだけ）"},
#  "補足":["ullAvailPhys は Windows が利用可能と見なす物理メモリ（キャッシュ分を含む）で、空きの目安"]}
def _windows_memory(call=None):
    try:
        import ctypes

        class MEMORYSTATUSEX(ctypes.Structure):
            # 構造体の並びは Win32 の MEMORYSTATUSEX と同じにする
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

        st = MEMORYSTATUSEX()
        st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if call is None:  # 実機の呼出し（Windows 以外では AttributeError になり、下で (None, None) にする）
            def call(s):
                return ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
        if not call(st):
            return None, None
        # 総量と空きは同じ呼出しの結果。0 以下は取れなかったものとして None にする
        total = int(st.ullTotalPhys)
        avail = int(st.ullAvailPhys)
        return (total if total > 0 else None), (avail if avail > 0 else None)
    except Exception:  # Windows 以外・API の失敗は、取れなかったものとして扱う
        return None, None


# {"責務":{"_windows_ram_total":"Windows の RAM の総量を読む（_windows_memory の総量の側）。取れない時は None"},
#  "引数":{"call":"_windows_memory に渡す GlobalMemoryStatusEx の差し替え（省略時は kernel32）"},
#  "戻り値":{"bytes":"RAM の総量（バイト）、または None"},
#  "副作用":{"外部":"Windows の API を 1 回呼ぶ（読むだけ）"}}
def _windows_ram_total(call=None):
    return _windows_memory(call)[0]


# {"責務":{"read_apple_ram_total":"Apple の RAM の総量を sysctl hw.memsize で読む。取れない時は None"},
#  "処理":["_run_cmd で sysctl -n hw.memsize を呼ぶ","出力を整数にし、正の値ならバイトで返す","呼べない・読めない・0 以下は None"],
#  "引数":{"run":"外部コマンドを引数の並びで呼ぶ関数（試験で差し替える。省略時は _run_cmd）"},
#  "戻り値":{"bytes":"RAM の総量（バイト）、または None"},
#  "副作用":{"外部":"sysctl を 1 回呼ぶ（読むだけ）"}}
def read_apple_ram_total(run=None):
    run = run or _run_cmd
    out = run(["sysctl", "-n", "hw.memsize"])
    try:
        total = int(str(out).strip())
    except ValueError:
        return None
    return total if total > 0 else None


# {"責務":{"read_apple_ram_free":"Apple の RAM の空きを、sysctl の空きページ数（vm.page_free_count）とページサイズ（hw.pagesize）の積で読む（U905）。取れない時は None"},
#  "処理":["sysctl -n vm.page_free_count と hw.pagesize を _run_cmd で呼ぶ","どちらかが呼べない・読めない・0 以下なら None","両方取れたら空きページ数 × ページサイズをバイトで返す"],
#  "引数":{"run":"外部コマンドを引数の並びで呼ぶ関数（試験で差し替える。省略時は _run_cmd）"},
#  "戻り値":{"bytes":"RAM の空き（バイト）、または None"},
#  "副作用":{"外部":"sysctl を 2 回呼ぶ（読むだけ）"},
#  "補足":["空きページだけを数えるので、解放可能なキャッシュ（inactive）は含まない。空きは控えめに出る（未確定）"]}
def read_apple_ram_free(run=None):
    run = run or _run_cmd

    def _positive_int(out):
        try:
            v = int(str(out).strip())
        except ValueError:
            return None
        return v if v > 0 else None

    pages = _positive_int(run(["sysctl", "-n", "vm.page_free_count"]))
    size = _positive_int(run(["sysctl", "-n", "hw.pagesize"]))
    if pages is None or size is None:
        return None
    return pages * size


# {"責務":{"read_amd_vram":"rocm-smi の 1 回の出力から、全 GPU の VRAM の使用量と総量の合計（バイト）を同時に読む。rocm-smi は 1 回だけ呼ぶ（U906）"},
#  "処理":["rocm-smi --showmeminfo vram を 1 回呼ぶ（無い・失敗・空は (None, None)）","「GPU[n] : VRAM Total Used Memory (B) : 数値」の行を全て拾い、合計を使用量とする","「GPU[n] : VRAM Total Memory (B) : 数値」の行を全て拾い、合計を総量とする（Used の行とは別）","拾えなかった方は None にする（GPU が無い扱いにはしない）"],
#  "引数":{"run":"外部コマンドを引数の並びで呼ぶ関数（試験で差し替える。省略時は _run_cmd）"},
#  "戻り値":{"used":"全 GPU の VRAM 使用量の合計（バイト）、または None","total":"全 GPU の VRAM 総量の合計（バイト）、または None"},
#  "副作用":{"外部":"rocm-smi を 1 回呼ぶ（読むだけ）"},
#  "補足":["出力の形が変わって読めない時は None にする。NVIDIA の検知（resource_modes.detect_gpu_busy）とは別物"]}
def read_amd_vram(run=None):
    run = run or _run_cmd
    out = run(["rocm-smi", "--showmeminfo", "vram"])
    if not out:
        return None, None
    text = str(out)
    used = [int(m) for m in re.findall(r"GPU\[\d+\]\s*:\s*VRAM Total Used Memory \(B\)\s*:\s*(\d+)", text)]
    total = [int(m) for m in re.findall(r"GPU\[\d+\]\s*:\s*VRAM Total Memory \(B\)\s*:\s*(\d+)", text)]
    return (sum(used) if used else None), (sum(total) if total else None)


# {"責務":{"read_amd_vram_used":"rocm-smi の VRAM 使用量の出力から、全 GPU の使用量の合計（バイト）を読む。取れない時は None（安全側）"},
#  "引数":{"run":"外部コマンドを引数の並びで呼ぶ関数（試験で差し替える。省略時は _run_cmd）"},
#  "戻り値":{"bytes":"全 GPU の VRAM 使用量の合計（バイト）、または None"},
#  "副作用":{"外部":"rocm-smi を 1 回呼ぶ（読むだけ）"},
#  "補足":["read_amd_vram の使用量だけを返す薄いラッパー"]}
def read_amd_vram_used(run=None):
    return read_amd_vram(run)[0]


# {"責務":{"read_amd_vram_total":"rocm-smi の VRAM の総量の出力から、全 GPU の総量の合計（バイト）を読む。取れない時は None（安全側）"},
#  "引数":{"run":"外部コマンドを引数の並びで呼ぶ関数（試験で差し替える。省略時は _run_cmd）"},
#  "戻り値":{"bytes":"全 GPU の VRAM の総量の合計（バイト）、または None"},
#  "副作用":{"外部":"rocm-smi を 1 回呼ぶ（読むだけ）"},
#  "補足":["空き VRAM は総量から使用量を引いて求める（hardware.detect が行う）","read_amd_vram の総量だけを返す薄いラッパー"]}
def read_amd_vram_total(run=None):
    return read_amd_vram(run)[1]


# {"責務":{"detect_platform_resources":"AMD の GPU 使用量と、Windows・Apple の RAM の総量を読む。extra_out を渡した時は空きも読む（U905）。Linux の RAM は hardware.detect が読むので、ここでは扱わない"},
#  "処理":["system が Windows なら _windows_memory で RAM の総量（と extra_out の時は空き）を 1 回で読む","Darwin なら read_apple_ram_total で総量を読み、extra_out の時は read_apple_ram_free で空きを読む","それ以外は RAM の総量・空きを None にする（Linux の結果は変えない）","AMD の VRAM は read_amd_vram で 1 回だけ読み、使用量を戻り値に入れる（U906）","extra_out が渡された時だけ、AMD の総量と RAM の空きを extra_out に入れる（戻り値の形は変えない）"],
#  "引数":{"system":"OS の名前（省略時は platform.system()）","run":"外部コマンドの差し替え（read_apple_ram_total・read_apple_ram_free・read_amd_vram に渡す）","call":"Windows の API の差し替え（_windows_memory に渡す）","extra_out":"省略可。渡すと amd_vram_total_bytes（AMD の VRAM 総量、取れない時 None）と ram_free_bytes（RAM の空き、取れない時 None）を入れる辞書"},
#  "戻り値":{"result":"ram_total_bytes（Windows・Apple の RAM の総量、取れない・他の OS は None）と amd_vram_used_bytes（取れない時 None）を持つ辞書"},
#  "副作用":{"外部":"Windows の API・sysctl・rocm-smi を読むだけ（run と call を渡せば呼ばない）","引数":"extra_out を渡した時は、その辞書に amd_vram_total_bytes と ram_free_bytes を入れる"},
#  "補足":["rocm-smi は 1 回だけ呼ぶ（U906。以前は使用量と総量で 2 回呼ばれていた）","空きは extra_out を渡した時だけ読む（渡さない既存の呼出しは従来どおり）"]}
def detect_platform_resources(system=None, run=None, call=None, extra_out=None):
    system = system or platform.system()
    ram_free = None
    if system == "Windows":
        # 総量と空きは同じ API の 1 回の呼出しで取る（U905）
        ram_total, ram_free = _windows_memory(call)
    elif system == "Darwin":
        ram_total = read_apple_ram_total(run)
        if extra_out is not None:  # 空きは要る時だけ sysctl を呼ぶ
            ram_free = read_apple_ram_free(run)
    else:
        ram_total = None  # Linux などは hardware.detect の結果をそのまま使う
    # rocm-smi は 1 回だけ呼び、使用量と総量の両方を同じ出力から取る
    used, total = read_amd_vram(run)
    if extra_out is not None:  # 呼び出し側が求めた時だけ入れる（既存の戻り値の形は変えない）
        extra_out["amd_vram_total_bytes"] = total
        extra_out["ram_free_bytes"] = ram_free if ram_total is not None else None
    return {"ram_total_bytes": ram_total, "amd_vram_used_bytes": used}
