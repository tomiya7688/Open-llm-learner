# 機器判定（U398）。学習の前に RAM・VRAM・コア数を読み、学習の規模が入るかを概算で見積もる。
# {"責務":{"module":"この PC の資源を読み、設定の学習に要るおおよその量と比べて、入るかを判定する。入らない時は理由と小さいプリセットの候補を返す"},
#  "処理":["detect: RAM・コア数・VRAM を読む","estimate_train_bytes: 必要量を概算する","check_fits: 入るかを判定する","alternatives: 入る小さいプリセットを探す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"/proc/meminfo を読むだけ"}}
import os

VOCAB_BASE = 256  # バイト語彙の数（trainer.VOCAB と同じ。循環 import を避けるため複製）
ACT_COEF = 16  # 活性化の概算の係数（バイト）。実測ではなく目安


# {"責務":{"_read_ram":"/proc/meminfo の MemAvailable（無ければ MemTotal）をバイトで返す"},
#  "戻り値":{"bytes":"バイト数。取れない時は None"}}
def _read_ram():
    try:
        found = {}
        with open("/proc/meminfo", encoding="ascii") as f:
            for line in f:
                key, _, rest = line.partition(":")
                if key in ("MemAvailable", "MemTotal"):
                    found[key] = int(rest.split()[0]) * 1024  # kB → バイト
        return found.get("MemAvailable", found.get("MemTotal"))
    except (OSError, ValueError, IndexError):
        return None


# {"責務":{"_platform_resources":"OS ごとの資源（Windows・Apple の RAM 総量、AMD の VRAM 使用量と総量）を user_profile から読む。失敗時は空の辞書"},
#  "処理":["extra の辞書を用意し、user_profile.detect_platform_resources に extra_out として渡す（rocm-smi は 1 回だけ呼ばれる）","戻った辞書と extra を合わせて返す（extra の amd_vram_total_bytes を含める）","例外や None が返った時は空の辞書にする"],
#  "戻り値":{"res":"detect_platform_resources の結果の辞書（ram_total_bytes・amd_vram_used_bytes）に amd_vram_total_bytes と ram_free_bytes（U905）を加えたもの、または {}"},
#  "エラー":{"なし":"例外はすべて捕まえ、取れなかったものとして扱う（学習の判定を止めない）"},
#  "副作用":{"外部":"Windows の API・sysctl・rocm-smi を読むだけ（rocm-smi は 1 回）"}}
def _platform_resources():
    try:
        import user_profile
        extra = {}  # 同じ rocm-smi の出力から取れた AMD の総量（U906。二度目の呼出しを避ける）
        res = user_profile.detect_platform_resources(extra_out=extra) or {}
        return {**res, **extra}
    except Exception:  # 読めない時は、OS 別の資源が無いものとして既定の経路に戻す
        return {}


# {"責務":{"_amd_vram_free":"AMD の空き VRAM（総量 − 使用量）をバイトで返す。総量か使用量が取れない時は None"},
#  "処理":["res の amd_vram_used_bytes が None なら None","総量は res の amd_vram_total_bytes を使う（_platform_resources が同じ rocm-smi の出力から取ったもの。U906）","その鍵が無い時だけ user_profile.read_amd_vram_total で総量を読む（取れない時は None）","総量から使用量を引き、0 未満は 0 にする"],
#  "引数":{"res":"_platform_resources の結果の辞書"},
#  "戻り値":{"bytes":"AMD の空き VRAM（バイト）、または None"},
#  "エラー":{"なし":"例外は捕まえて None にする"},
#  "副作用":{"外部":"鍵が無い時だけ rocm-smi を 1 回呼ぶ（読むだけ）"}}
def _amd_vram_free(res):
    used = res.get("amd_vram_used_bytes")
    if used is None:
        return None
    if "amd_vram_total_bytes" in res:  # 同じ出力から取った総量を使う（rocm-smi を増やさない）
        total = res["amd_vram_total_bytes"]
    else:
        try:
            import user_profile
            total = user_profile.read_amd_vram_total()
        except Exception:  # 総量が読めない時は空きを出さない
            return None
    if total is None:
        return None
    return max(0, int(total) - int(used))


# {"責務":{"detect":"RAM・コア数・VRAM に加え、storage_path のストレージの空き（U556）を読む。AMD・Apple・Windows の資源は取れた時だけ既定の値に入れる（U902）"},
#  "処理":["torch で NVIDIA の空き VRAM を読む（取れない時は 0）","_platform_resources で OS 別の資源（RAM の総量と空き、AMD の VRAM）を読む","Windows・Apple の RAM 総量が取れた時は ram_bytes に入れる（Linux は従来どおり /proc/meminfo）","RAM の空きも取れた時は、ram_bytes を空きの値にする（総量を上限とする。U905）","VRAM が 0 の時だけ、AMD の空き VRAM（取れた時）を入れる","storage_path の空きを読む"],
#  "引数":{"storage_path":"空きを読む場所（空文字なら読まず、storage_free_bytes は None）"},
#  "戻り値":{"ram_bytes":"利用可能な RAM（取れない時 None）。Windows・Apple は空きが取れた時は空き、取れない時は RAM の総量","cores":"コア数（取れない時 None）","vram_bytes":"GPU の空き記憶（使えない時 0）","storage_free_bytes":"ストレージの空きバイト数（取れない・未指定の時 None。不明は未測定として扱う）"},
#  "補足":["Windows・Apple の空きは U905 で取る。空きが取れない時は ram_bytes が総量のままになる（既定への後退）","検出の結果の形（キー）は変えない"],
#  "副作用":{"ファイル":"/proc/meminfo と storage_path の空き（disk_usage）を読むだけ","外部":"Windows の API・sysctl・rocm-smi を読むだけ"}}
def detect(storage_path=""):
    vram = 0
    try:
        import torch
        if torch.cuda.is_available():
            vram = int(torch.cuda.mem_get_info()[0])
    except Exception:  # GPU の状態が読めない時は、無いものとして扱う
        vram = 0
    # OS 別の資源（U822）。取れない時は既定の経路（Linux の従来の読取り）に任せる
    res = _platform_resources()
    ram = _read_ram()
    plat_ram = res.get("ram_total_bytes")
    if plat_ram:  # Windows・Apple の RAM 総量が取れた時だけ入れる
        ram = int(plat_ram)
        plat_free = res.get("ram_free_bytes")
        if plat_free:  # 空きが取れた時は空きを入れる（U905。総量より大きくはしない。取れない時は総量のまま）
            ram = min(int(plat_free), ram)
    if not vram:  # NVIDIA の空きが取れない時だけ、AMD の空きを入れる
        amd_free = _amd_vram_free(res)
        if amd_free:
            vram = amd_free
    # 空きの読取りは user_profile の read_free_bytes を使う（U505）。取れない時は None
    import user_profile
    free = user_profile.read_free_bytes(storage_path)
    return {"ram_bytes": ram, "cores": os.cpu_count(), "vram_bytes": vram,
            "storage_free_bytes": free}


# {"責務":{"_param_count":"設定からパラメータ数を概算する（概算）"},
#  "引数":{"cfg":"学習設定（arch・d_model・n_layer・vocab_merges）"},"戻り値":{"count":"パラメータ数（int）"}}
def _param_count(cfg):
    d, n = int(cfg.get("d_model", 64)), int(cfg.get("n_layer", 2))
    vocab = VOCAB_BASE + int(cfg.get("vocab_merges", 0) or 0)
    per_layer = {"lstm": 8 * d * d, "gru": 6 * d * d}.get(cfg.get("arch", "transformer"), 12 * d * d)
    return 2 * vocab * d + n * per_layer  # 埋め込み + 出力層 + 各層


# {"責務":{"estimate_train_bytes":"学習に要るおおよそのバイト数を返す。あくまで概算で、実測値ではない"},
#  "処理":["重み: パラメータ × 4 バイト（float32）","Adam の状態: 重みの 2 倍","勾配: 重みと同じ","活性化: batch × context × d_model × n_layer × 16"],
#  "引数":{"cfg":"学習設定"},"戻り値":{"bytes":"概算のバイト数（int）"}}
def estimate_train_bytes(cfg):
    params = _param_count(cfg) * 4  # 概算: float32 は 4 バイト
    adam = 2 * params
    grads = params
    act = int(cfg.get("batch_size", 16)) * int(cfg.get("context", 64)) * int(cfg.get("d_model", 64)) * int(cfg.get("n_layer", 2)) * ACT_COEF
    return params + adam + grads + act


# {"責務":{"check_fits":"必要量が利用可能な量の margin 倍以内かを判定する。対象機器（target）が gpu なら空き VRAM、cpu なら空き RAM を見る。target 省略時は従来どおり、VRAM が 0（または device が cpu）の時は RAM で判定する"},
#  "処理":["target が None: 従来の判定（VRAM > 0 かつ device が cpu でなければ VRAM、それ以外は RAM）","target が gpu: VRAM の空きで判定（0 は読めない扱い）","target が cpu: RAM の空きで判定","利用可能量が読めない（None か 0）時は止めない"],
#  "引数":{"cfg":"学習設定","hw":"detect の結果の形","margin":"使ってよい割合（既定 0.8）","target":"学習の対象機器。\"cpu\"・\"gpu\"・省略（None＝従来の判定）"},
#  "戻り値":{"result":"(True, None) か (False, 理由の文字列)"},
#  "エラー":{"InputError":"target が cpu・gpu・None 以外の時"}}
def check_fits(cfg, hw, margin=0.8, target=None):
    import trainer  # 循環 import を避けるため、使う時に読む
    need = estimate_train_bytes(cfg)
    vram = hw.get("vram_bytes") or 0
    if target is None:  # 従来の判定（引数が省略された時の挙動を変えない）
        if vram > 0 and cfg.get("device") != "cpu":
            avail, where = vram, "VRAM"
        else:
            avail, where = hw.get("ram_bytes"), "RAM"
    elif target == "gpu":
        avail, where = vram, "VRAM"
    elif target == "cpu":
        avail, where = hw.get("ram_bytes"), "RAM"
    else:
        trainer.fail("target は cpu か gpu にしてください")
    if not avail:
        return True, None  # 資源が読めない時は止めない（判定できないため）
    if need <= avail * margin:
        return True, None
    return False, (f"学習に約 {need / 2**20:.0f} MiB 要る見込みですが、{where} の利用可能量 {avail / 2**20:.0f} MiB の "
                   f"{int(margin * 100)}% に収まりません（概算）。小さいプリセットか設定にしてください")


# {"責務":{"alternatives":"入る小さいプリセットの id を、必要量の大きい順に返す"},
#  "引数":{"cfg":"学習設定（device を引き継ぐ）","hw":"detect の結果の形","margin":"使ってよい割合"},"戻り値":{"ids":"プリセット id の一覧"}}
def alternatives(cfg, hw, margin=0.8):
    import presets
    found = []
    for p in presets.PRESETS:
        c = dict(cfg)
        c.update(p["settings"])
        if check_fits(c, hw, margin)[0]:
            found.append((estimate_train_bytes(c), p["id"]))
    return [i for _, i in sorted(found, reverse=True)]
