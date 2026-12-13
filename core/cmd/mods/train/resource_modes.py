# 応答待ちの優先度・占有の方式・GPU 使用中の退避（U396）。resources.py（U400）の上に、応答の有無で資源を切り替える層を足す。
# {"責務":{"module":"serve_mode・idle_nice・busy_nice・idle_threads・busy_threads の検査と切り替え、他の作業の GPU 使用の検知、yield_when_gpu_busy による pause_file の操作"},
#  "処理":["validate_modes: 設定を検査して補完する","detect_gpu_busy: nvidia-smi で他のプロセスの GPU 使用を読む","ResourceModes: 応答の開始・終了で nice と threads を切り替え、GPU 使用中は pause_file を立てる"],
#  "副作用":{"プロセス":"優先度とスレッド数を変える","ファイル":"yield_when_gpu_busy が有効な時だけ pause_file を作る・消す","外部":"nvidia-smi を 1 回ずつ呼ぶ（読むのはプロセス番号とメモリ量だけ）"}}
import os
import shutil
import subprocess

import idle_window
import resources
import user_profile

SERVE_MODES = ("limited", "full")
DEFAULTS = {"serve_mode": "limited", "idle_nice": 10, "busy_nice": 0, "idle_threads": 1,
            "busy_threads": 0, "yield_when_gpu_busy": False, "gpu_busy_min_mb": 256}  # 初期値。実測の根拠は無い（未確定）


# {"責務":{"ResourceModeError":"資源の方式の設定の誤りを表す例外（黙って補正せず拒否する）"}}
class ResourceModeError(ValueError):
    pass


# {"責務":{"_int_in":"整数の設定が範囲内かを検査する（真偽値は整数として扱わない）"},
#  "引数":{"name":"設定名","value":"値","lo":"下限","hi":"上限"},"戻り値":{"value":"検査済みの整数"},
#  "エラー":{"ResourceModeError":"整数でない・範囲外"}}
def _int_in(name, value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ResourceModeError(f"{name} は {lo} から {hi} の整数で指定してください: {value!r}")
    return value


# {"責務":{"validate_modes":"方式の設定を検査し、足りない項目を既定で補った新しい辞書を返す"},
#  "処理":["未知でない項目だけを DEFAULTS に重ねる","serve_mode は limited か full だけ","nice は 0 から 19、threads は 0 から 1024（busy_threads の 0 は自動）、idle_threads は 1 以上"],
#  "引数":{"cfg":"学習設定または利用者の設定（方式の項目だけを読む）"},"戻り値":{"modes":"検査済みの辞書"},
#  "エラー":{"ResourceModeError":"型や範囲の誤り、不正な serve_mode"}}
def validate_modes(cfg):
    m = dict(DEFAULTS)
    m.update({k: cfg[k] for k in DEFAULTS if k in cfg})
    if m["serve_mode"] not in SERVE_MODES:
        raise ResourceModeError(f"serve_mode は limited か full で指定してください: {m['serve_mode']!r}")
    _int_in("idle_nice", m["idle_nice"], 0, 19)
    _int_in("busy_nice", m["busy_nice"], 0, 19)
    _int_in("idle_threads", m["idle_threads"], 1, 1024)
    _int_in("busy_threads", m["busy_threads"], 0, 1024)
    _int_in("gpu_busy_min_mb", m["gpu_busy_min_mb"], 1, 1 << 20)
    if not isinstance(m["yield_when_gpu_busy"], bool):
        raise ResourceModeError("yield_when_gpu_busy は真偽値で指定してください")
    return m


# {"責務":{"defaults_from_profile":"類型の既定の CPU スレッド数（論理コア数の割合）を、資源の設定の既定へ接続する（U948・候補 M1）"},
#  "処理":["user_profile.defaults_for で類型の threads を求める","threads が 1 以上（コア数が取れた）時だけ idle_threads と busy_threads に入れる","取れない（0）時は DEFAULTS の値を残す","nice・serve_mode など他の項目は DEFAULTS のまま"],
#  "引数":{"ptype":"類型 A〜I（一般の人は B・C・F）","hw":"detect の形の機器情報（cores を読む）"},
#  "戻り値":{"result":"DEFAULTS を複製し、threads の項目を類型の既定に合わせた辞書"},
#  "補足":"DEFAULTS 自体は変えない。既存の試験と呼び出しの既定の値を保つため"}
def defaults_from_profile(ptype, hw):
    # 類型の既定のスレッド数を求め、取れた時だけ待機と応答の両方に入れる
    m = dict(DEFAULTS)
    threads = user_profile.defaults_for(ptype, hw)["threads"]
    if threads >= 1:
        m["idle_threads"] = threads
        m["busy_threads"] = threads
    return m


# {"責務":{"detect_gpu_busy":"他のプロセスが GPU の記憶を使っているかを nvidia-smi で読む"},
#  "処理":["nvidia-smi が無ければ None","計算用プロセスの pid と使用 MiB を読み、自分の pid は除く","min_mb 以上を使う他のプロセスがあれば True"],
#  "引数":{"min_mb":"使用中とみなす最小の MiB","own_pid":"除く自分の pid（省略時は os.getpid）"},
#  "戻り値":{"busy":"True（使用中）・False（使われていない）・None（検知できない）"},
#  "副作用":{"外部":"nvidia-smi を 1 回呼ぶ（1 秒で打ち切る）"},
#  "補足":"画面描画だけの GPU 使用は計算用プロセスに出ないため拾えない。AMD・Apple は未対応（未確定）"}
def detect_gpu_busy(min_mb, own_pid=None):
    exe = shutil.which("nvidia-smi")
    if not exe:
        return None
    own = os.getpid() if own_pid is None else own_pid
    try:
        out = subprocess.run([exe, "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=1, check=True).stdout
        busy = False
        for line in out.splitlines():
            pid, _, mem = line.partition(",")
            if not line.strip():
                continue
            if int(pid) != own and int(mem) >= min_mb:
                busy = True
        return busy
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


# 走行中に変えられる上限の項目（U831）。学習は checkpoint の間隔ごとにこの項目だけを読み直す
LIVE_KEYS = ("idle_nice", "idle_threads", "gpu_busy_min_mb")
_LIVE = {"version": 0, "settings": None}  # 同じプロセス内で変えた上限の発行版（update が書き、学習が読む）


# {"責務":{"publish_live":"走行中に変えた上限を、学習が読める場所へ発行する（版を 1 つ進める）"},
#  "引数":{"settings":"LIVE_KEYS の項目だけの辞書"},
#  "副作用":{"プロセス":"モジュールの発行欄（version・settings）を書き換える"}}
def publish_live(settings):
    # 発行欄の版を進め、設定の写しを残す。読む側は版の変化で新しい設定があるかを知る
    _LIVE["version"] += 1
    _LIVE["settings"] = {k: settings[k] for k in LIVE_KEYS}


# {"責務":{"live_version":"発行された上限の版を返す（発行が無ければ 0）"},"戻り値":{"version":"整数"}}
def live_version():
    return _LIVE["version"]


# {"責務":{"live_settings":"最後に発行された上限の写しを返す（発行が無ければ None）"},
#  "戻り値":{"settings":"LIVE_KEYS の項目の辞書、または None"}}
def live_settings():
    return None if _LIVE["settings"] is None else dict(_LIVE["settings"])


# {"責務":{"ResourceModes":"応答の開始・終了で nice と threads を切り替え、GPU 使用中は pause_file で学習を止める"},
#  "フィールド":{"modes":"検査済みの設定","base_nice":"開始時の優先度（戻す先の基準）","pause_file":"退避に使う印（空は退避しない）","yield_enabled":"退避が有効に動けるか","yielded":"この制御が印を立てたか","warnings":"適用できなかった内容"}}
class ResourceModes:
    # {"責務":{"__init__":"設定を検査し、退避が使えるかを調べる。検知できない時は無効のまま警告する"},
    #  "処理":["validate_modes で検査","yield_when_gpu_busy が有効でも、pause_file が空か GPU の使用を検知できなければ無効にして warnings に残す"],
    #  "引数":{"cfg":"設定（pause_file も読む）","detect":"検知関数（試験で差し替える。省略時 detect_gpu_busy）"},
    #  "副作用":{"外部":"検知の確認で detect を 1 回呼ぶ"},"エラー":{"ResourceModeError":"設定の誤り"}}
    def __init__(self, cfg, detect=None):
        self.modes = validate_modes(cfg)
        self.pause_file = cfg.get("pause_file", "") or ""
        self.detect = detect or detect_gpu_busy
        self.warnings = []
        self.yielded = False
        self.yield_enabled = False
        self.busy = False  # 応答中か（update が今の状態へ設定を反映するために持つ）
        self.base_nice = self._current_nice()
        self._refresh_yield()

    # {"責務":{"_refresh_yield":"yield_when_gpu_busy の設定から、退避が有効に動けるかを決め直す"},
    #  "処理":["設定が無効なら yield_enabled を偽にする","有効でも pause_file が空か GPU の使用を検知できなければ無効にして warnings に残す"],
    #  "副作用":{"外部":"検知の確認で detect を 1 回呼ぶことがある"}}
    def _refresh_yield(self):
        self.yield_enabled = False
        if self.modes["yield_when_gpu_busy"]:
            if not self.pause_file:
                self.warnings.append("yield_when_gpu_busy には pause_file が要ります。退避は無効のままです")
            elif self.detect(self.modes["gpu_busy_min_mb"]) is None:
                self.warnings.append("GPU の使用を検知できないため、yield_when_gpu_busy は無効のままです")
            else:
                self.yield_enabled = True

    # {"責務":{"update":"走行中に設定の一部を変え、今の状態（応答中か待機中か）にすぐ反映する（U712）"},
    #  "処理":["今の設定に変更を重ねて validate_modes で検査する（誤りなら何も変えない）","設定を差し替え、退避の可否を決め直す","退避を無効にした時、自分が立てた印があれば外す","応答中なら on_busy、待機中なら on_idle を呼んで優先度とスレッド数を合わせる"],
    #  "引数":{"changes":"変えたい項目の辞書（DEFAULTS のキーだけ。未知のキーは拒否）"},"戻り値":{"result":"modes（新しい設定）・applied（on_busy か on_idle の結果）・warnings"},
    #  "副作用":{"プロセス":"優先度とスレッド数を変える","ファイル":"退避を無効にした時に自分が立てた pause_file の印を外すことがある"},"エラー":{"ResourceModeError":"設定の誤り・未知のキー"}}
    def update(self, changes):
        if not isinstance(changes, dict):
            raise ResourceModeError("変更は辞書で指定してください")
        unknown = sorted(k for k in changes if k not in DEFAULTS)
        if unknown:
            raise ResourceModeError(f"未知の項目です: {', '.join(unknown)}")
        merged = dict(self.modes)
        merged.update(changes)
        new = validate_modes(merged)  # 誤りの時はここで例外になり、今の設定は変わらない
        self.warnings = []
        self.modes = new
        self._refresh_yield()
        if not self.yield_enabled and self.yielded:
            self.yielded = False
            idle_window.apply_pause(self.pause_file, True)  # 自分が立てた印は、退避をやめた時に外す
        applied = self.on_busy() if self.busy else self.on_idle()
        publish_live(self.modes)  # 走行中の学習が次の checkpoint の区間で読み直せるように発行する（U831）
        return {"modes": dict(self.modes), "applied": applied, "warnings": list(self.warnings)}

    # {"責務":{"reload":"学習の checkpoint の区間ごとに、上限（LIVE_KEYS）の変更だけを読み直して次の区間から適用する（U831）"},
    #  "処理":["cfg の LIVE_KEYS のうち今と違う項目だけを集める。無ければ何もせず [] を返す（OS の呼び出しも無い）","今の設定に変更を重ねて validate_modes で検査する（誤りなら例外で、今の設定は変えない）","設定を差し替え、gpu_busy_min_mb が変わった時は退避の可否を決め直す","退避を無効にした時、自分が立てた印があれば外す","応答中でなく idle_nice か idle_threads が変わった時だけ on_idle で優先度とスレッド数を合わせる"],
    #  "引数":{"cfg":"読み直した設定の辞書（LIVE_KEYS 以外の項目は読まない）"},
    #  "戻り値":{"changed":"変わった項目の名前の一覧（変更が無ければ空）"},
    #  "副作用":{"プロセス":"優先度とスレッド数を変えることがある","ファイル":"退避を無効にした時に自分が立てた pause_file の印を外すことがある"},
    #  "エラー":{"ResourceModeError":"cfg が辞書でない、または値の誤り（この時は何も変えない）"}}
    def reload(self, cfg):
        if not isinstance(cfg, dict):
            raise ResourceModeError("読み直す設定は辞書で指定してください")
        given = {k: cfg[k] for k in LIVE_KEYS if k in cfg}
        merged = dict(self.modes)
        merged.update(given)
        new = validate_modes(merged)  # 変更の有無に関わらず検査する（True は 1 と等しいので比べると漏れる）。誤りの時は今の設定を変えない
        changes = [k for k in given if new[k] != self.modes[k]]
        if not changes:
            return []  # 変更が無い時は、今までと同じ動き（OS の呼び出しも無い）
        self.modes = new
        if "gpu_busy_min_mb" in changes:
            self._refresh_yield()
            if not self.yield_enabled and self.yielded:
                self.yielded = False
                idle_window.apply_pause(self.pause_file, True)  # 自分が立てた印は、退避をやめた時に外す
        if not self.busy and ("idle_nice" in changes or "idle_threads" in changes):
            self.on_idle()  # 応答中の時は busy 側の値を使うので、待機側の値は次の待機で反映する
        return sorted(changes)

    # {"責務":{"_current_nice":"現在のプロセスの優先度を返す（取れない環境は 0）"},"戻り値":{"nice":"整数"}}
    def _current_nice(self):
        try:
            return os.getpriority(os.PRIO_PROCESS, 0)
        except (AttributeError, OSError):
            return 0

    # {"責務":{"_set_nice":"開始時の優先度に offset を足した値へ優先度を合わせる。戻す方向の失敗は警告にする"},
    #  "引数":{"offset":"開始時からの増分（0 から 19）"},"戻り値":{"applied":"合わせた値。失敗は None"},
    #  "副作用":{"プロセス":"優先度を変える（19 を上限にする）"},
    #  "補足":"上げる方向は常に許される。下げる（戻す）方向は権限が無いと失敗するため、失敗は例外にせず warnings に残す"}
    def _set_nice(self, offset):
        target = min(19, self.base_nice + offset)
        try:
            os.setpriority(os.PRIO_PROCESS, 0, target)
            return target
        except (AttributeError, OSError) as e:
            self.warnings.append(f"nice を {target} に合わせられませんでした: {e}")
            return None

    # {"責務":{"_set_threads":"スレッド数を合わせる（0 は変えない）"},"引数":{"n":"スレッド数"},"戻り値":{"applied":"合わせた数。失敗は 0"},
    #  "副作用":{"プロセス":"torch のスレッド数を変える"}}
    def _set_threads(self, n):
        if not n:
            return 0
        try:
            import torch
            torch.set_num_threads(n)
            return n
        except Exception as e:  # 変えられなくても応答は続ける
            self.warnings.append(f"threads を適用できませんでした: {e}")
            return 0

    # {"責務":{"on_busy":"応答の開始時に、優先度を既定へ戻しスレッド数を上げる。full は何も下げないので変えない"},
    #  "戻り値":{"result":"nice_applied・threads_applied"}}
    def on_busy(self):
        self.busy = True
        if self.modes["serve_mode"] == "full":
            return {"nice_applied": None, "threads_applied": 0}
        threads = self.modes["busy_threads"] or (os.cpu_count() or 1)
        return {"nice_applied": self._set_nice(self.modes["busy_nice"]), "threads_applied": self._set_threads(threads)}

    # {"責務":{"on_idle":"応答の終了時（待機中）に、優先度を上げスレッド数を下げる。full は常に使い切るので変えない"},
    #  "戻り値":{"result":"nice_applied・threads_applied"}}
    def on_idle(self):
        self.busy = False
        if self.modes["serve_mode"] == "full":
            return {"nice_applied": None, "threads_applied": 0}
        return {"nice_applied": self._set_nice(self.modes["idle_nice"]), "threads_applied": self._set_threads(self.modes["idle_threads"])}

    # {"責務":{"poll_gpu":"他の作業の GPU 使用を調べ、使用中は pause_file を立て、使われなくなったら自分が立てた印だけを外す"},
    #  "処理":["退避が無効なら何もしない","検知が None になったら、立てた印があれば外さず（安全側）警告に残す","busy なら印を立てる。idle で、自分が立てた印なら消す"],
    #  "戻り値":{"action":"disabled・created・removed・unchanged・undetected"},
    #  "副作用":{"ファイル":"idle_window.apply_pause 経由で印を作る・消す"},
    #  "補足":"idle_window の印は消さない（yielded が True の時だけ消す）。印を立てた後の停止とチェックポイントは、既存の pause_requested の仕組みが行う"}
    def poll_gpu(self):
        if not self.yield_enabled:
            return "disabled"
        busy = self.detect(self.modes["gpu_busy_min_mb"])
        if busy is None:
            self.warnings.append("GPU の使用を検知できなくなりました。印は変えません")
            return "undetected"
        if busy:
            action = idle_window.apply_pause(self.pause_file, False)
            self.yielded = True
            return action
        if self.yielded:
            self.yielded = False
            return idle_window.apply_pause(self.pause_file, True)
        return "unchanged"
