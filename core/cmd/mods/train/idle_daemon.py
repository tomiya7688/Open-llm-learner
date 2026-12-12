# アイドル監視の常駐（U515）。一定の周期で idle_window_check を呼び、状態を持つ。既定では止まっていて、明示の start だけが動かす。
# {"責務":{"module":"周期の実行・止める・再開する、状態の公開（GET /resources の idle_monitor）"},
#  "処理":["IdleMonitor: スレッドで周期的に tick を呼ぶ","tick: 1 回判定して状態を更新する（失敗は安全側＝印を立てる）","status: 状態の辞書を返す","get_monitor・status: 既定の常駐（止まっている）"],
#  "副作用":{"スレッド":"start した時だけ 1 本の daemon スレッドを作る","ファイル":"pause_file を指定した時だけ idle_window 経由で操作する"}}
import datetime
import threading

import idle_window

MIN_INTERVAL = 1.0  # 周期の下限（秒）。短すぎる周期での停止・再開の繰り返しを避ける。初期値で実測の根拠は無い（未確定）
DEFAULT_INTERVAL = 30.0  # 周期の既定（秒）。初期値で実測の根拠は無い（未確定）


# {"責務":{"IdleMonitor":"周期の判定を行う常駐。生成しただけでは動かず、start で動き、stop で止まり、もう一度 start で再開する"},
#  "フィールド":{"req":"idle_window_check の要求（enabled・pause_file など）","interval":"周期（秒）","check":"判定関数（試験で差し替える）","state":"状態の辞書（lock で守る）"},
#  "補足":"周期の待ちは Event.wait で行い、stop はすぐ効く"}
class IdleMonitor:
    # {"責務":{"__init__":"要求と周期を受け取り、止まった状態で作る"},"引数":{"req":"idle_window_check の要求","interval":"周期の秒（下限あり）","check":"判定関数（省略時は idle_window.idle_window_check）"},
    #  "エラー":{"ValueError":"周期が数でない・下限未満"},"補足":"modes（U601）は resource_modes.ResourceModes 相当。あれば tick ごとに poll_gpu を呼び、GPU 使用中は窓を閉じる。省略時は従来どおり"}
    def __init__(self, req=None, interval=DEFAULT_INTERVAL, check=None, modes=None):
        if isinstance(interval, bool) or not isinstance(interval, (int, float)) or interval < MIN_INTERVAL:
            raise ValueError(f"interval は {MIN_INTERVAL} 秒以上の数にしてください")
        self.req = dict(req or {})
        self.interval = float(interval)
        self.check = check or idle_window.idle_window_check
        self.modes = modes
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None
        self._ticks = 0
        self._errors = 0
        self._last = None
        self._last_error = None
        self._last_at = None

    # {"責務":{"tick":"判定を 1 回行い、状態を更新する"},
    #  "処理":["modes があれば poll_gpu を 1 回呼ぶ（U601）","check を呼び、結果を保存する","GPU 使用中なら窓を閉じる（run を False、reason を gpu_busy）","例外の時は誤りを数え、pause_file があれば安全側で印を立てる"],"戻り値":{"result":"判定の辞書。失敗時は None"},
    #  "副作用":{"ファイル":"失敗時に pause_file を作ることがある。poll_gpu が pause_file を操作することがある"}}
    def tick(self):
        result, error = None, None
        try:
            if self.modes is not None:
                self.modes.poll_gpu()  # 周期ごとに GPU の使用を見て、印の立て外しをさせる
            result = self.check(dict(self.req))
            if self.modes is not None and getattr(self.modes, "yielded", False) and isinstance(result, dict):
                result = dict(result, run=False, reason="gpu_busy")  # 他の作業が GPU を使っている間は窓を閉じる
        except Exception as e:  # 判定の失敗でも常駐は止めず、停止側に倒す
            error = f"{type(e).__name__}: {e}"
            pause_file = self.req.get("pause_file")
            if isinstance(pause_file, str) and pause_file and self.req.get("enabled") is True:
                try:
                    idle_window.apply_pause(pause_file, False)
                except Exception:
                    pass  # 印も立てられない時は、状態の誤りとして残す
        with self._lock:
            self._ticks += 1
            self._last_at = datetime.datetime.now().isoformat(timespec="seconds")
            if error is None:
                self._last, self._last_error = result, None
            else:
                self._errors += 1
                self._last_error = error
        return result

    # {"責務":{"_loop":"stop されるまで、tick と周期の待ちを繰り返す"},"引数":{"stop":"この回の停止の合図"}}
    def _loop(self, stop):
        while not stop.is_set():
            self.tick()
            stop.wait(self.interval)

    # {"責務":{"start":"常駐を始める（止まっている時だけ。再開にも使う）"},"戻り値":{"started":"新しく始めたら True、既に動いていれば False"},
    #  "副作用":{"スレッド":"daemon スレッドを 1 本作る"}}
    def start(self):
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return False
            self._stop = threading.Event()
            self._thread = threading.Thread(target=self._loop, args=(self._stop,), name="idle-monitor", daemon=True)
            self._thread.start()
            return True

    # {"責務":{"stop":"常駐を止める。印は触らない（止めても学習の状態は変えない）"},"引数":{"timeout":"スレッドの終了を待つ秒"},"戻り値":{"stopped":"動いていて止めたら True"}}
    def stop(self, timeout=2.0):
        with self._lock:
            thread = self._thread
            self._stop.set()
        if thread is None or not thread.is_alive():
            return False
        thread.join(timeout)
        return True

    # {"責務":{"running":"常駐が動いているかを返す"},"戻り値":{"running":"真偽値"}}
    def running(self):
        with self._lock:
            return self._thread is not None and self._thread.is_alive()

    # {"責務":{"status":"状態の辞書を返す（GET /resources の idle_monitor。pause_file のパスは含めない）"},
    #  "戻り値":{"doc":"running・interval_seconds・ticks・errors・last_at・last_error・last（run・reason・now のみ）"}}
    def status(self):
        running = self.running()
        with self._lock:
            last = self._last
            summary = {k: last.get(k) for k in ("run", "reason", "now")} if isinstance(last, dict) else None
            return {"running": running, "interval_seconds": self.interval, "ticks": self._ticks, "errors": self._errors,
                    "last_at": self._last_at, "last_error": self._last_error, "last": summary}


_default = IdleMonitor()  # 既定の常駐。止まったまま（明示の start だけが動かす）


# {"責務":{"get_monitor":"既定の常駐を返す"},"戻り値":{"monitor":"IdleMonitor（既定は止まっている）"}}
def get_monitor():
    return _default


# {"責務":{"set_monitor":"既定の常駐を差し替える（起動側・試験用）。古い常駐は止める"},"引数":{"monitor":"IdleMonitor"},"戻り値":{"monitor":"設定した常駐"}}
def set_monitor(monitor):
    global _default
    old, _default = _default, monitor
    old.stop()
    return monitor


# {"責務":{"status":"既定の常駐の状態を返す"},"戻り値":{"doc":"IdleMonitor.status の辞書"}}
def status():
    return _default.status()


# {"責務":{"start_from_request":"要求を検査して常駐を作り直して始める（serve の idle_start と CLI の idle_start が共有する, U603）"},
#  "処理":["enabled と os_readers を真にした設定を作る（pause_file は使わない）","idle_threshold_seconds・idle_cpu_threshold_percent は 0 以上の数だけ受ける","IdleMonitor を作って差し替え、始める"],
#  "引数":{"req":"interval_seconds・idle_threshold_seconds・idle_cpu_threshold_percent・os_readers を持ちうる辞書"},"戻り値":{"doc":"status() の状態"},
#  "副作用":{"スレッド":"daemon スレッドを 1 本作る。古い常駐は止める"},"エラー":{"ValueError":"値が数でない・範囲外"}}
def start_from_request(req):
    cfg = {"enabled": True, "os_readers": req.get("os_readers", True) is True}
    for key in ("idle_threshold_seconds", "idle_cpu_threshold_percent"):
        if key in req:
            v = req[key]
            if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
                raise ValueError(f"{key} は 0 以上の数にしてください")
            cfg[key] = v
    monitor = IdleMonitor(cfg, req.get("interval_seconds", DEFAULT_INTERVAL))
    set_monitor(monitor).start()
    return status()


# {"責務":{"stop_default":"既定の常駐を止め、状態を返す（serve の idle_stop と CLI の idle_stop が共有する, U603）"},
#  "戻り値":{"doc":"status() の状態"},"副作用":{"スレッド":"動いていれば止める"}}
def stop_default():
    get_monitor().stop()
    return status()
