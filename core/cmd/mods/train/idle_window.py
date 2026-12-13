# 夜間・アイドル時の走行の判定（U421）。時間帯と操作の検知から、学習を走らせてよいかを決め、一時停止の印を立てる・外す。
# {"責務":{"module":"時間帯の判定、操作の検知値の読み取り、走行可否の判定、pause_file の操作"},
#  "処理":["in_window: 時刻が時間帯の中かを返す","read_idle_seconds: 最終入力からの経過秒を読む（取れない時は None）","decide: 走行可否と理由を返す","apply_pause: 印を立てる・外す","idle_window_check: op の本体"],
#  "副作用":{"ファイル":"apply_pause だけが pause_file を作る・消す","外部":"xprintidle があれば 1 回だけ呼ぶ（入力の内容は読まない）"}}
import datetime
import os
import re
import shutil
import subprocess
import time

import atomic_io
import resources

IDLE_DEFAULT_SECONDS = 300  # 入力の無音の既定（秒）。初期値で実測の根拠は無い（未確定）
CPU_DEFAULT_PERCENT = 20.0  # 他のプロセスの CPU 使用率の既定の上限（%）。初期値で実測の根拠は無い（未確定）
HHMM = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")
# 読取り関数が渡されなかったことを表す印（None は「取れなかった」を表し、区別する）
UNUSED = object()


# {"責務":{"IdleWindowError":"時間帯・検知値・設定の誤りを表す例外"}}
class IdleWindowError(ValueError):
    pass


# {"責務":{"parse_hhmm":"HH:MM を 0 時からの分に直す"},"引数":{"text":"例 23:00"},"戻り値":{"minutes":"0〜1439"},
#  "エラー":{"IdleWindowError":"形式が違う時"}}
def parse_hhmm(text):
    m = HHMM.match(text) if isinstance(text, str) else None
    if not m:
        raise IdleWindowError(f"時刻は HH:MM（24 時間）で指定してください: {text!r}")
    return int(m.group(1)) * 60 + int(m.group(2))


# {"責務":{"in_window":"時刻が時間帯の中かを返す。終了が開始より前なら日をまたぐ"},
#  "引数":{"now_minutes":"0 時からの分","start":"開始 HH:MM","end":"終了 HH:MM（開始以上は含まず、終了の分は外）"},
#  "戻り値":{"inside":"中なら True"},"エラー":{"IdleWindowError":"開始と終了が同じ、または形式の誤り"}}
def in_window(now_minutes, start, end):
    s, e = parse_hhmm(start), parse_hhmm(end)
    if s == e:
        raise IdleWindowError("開始と終了が同じ時刻です。時間帯を指定してください")
    return s <= now_minutes < e if s < e else (now_minutes >= s or now_minutes < e)


# {"責務":{"in_schedule":"曜日ごとの時間帯（idle_schedule）の中かを返す（U513）。日をまたぐ枠は、始まった日の枠として翌朝の終了まで有効"},
#  "引数":{"now_minutes":"0 時からの分","weekday":"曜日（0=月曜 … 6=日曜）","schedule":"[{days:[0〜6], start:HH:MM, end:HH:MM}] の配列"},
#  "戻り値":{"inside":"どれかの枠の中なら True"},"エラー":{"IdleWindowError":"形式の誤り、曜日の誤り、開始と終了が同じ"}}
def in_schedule(now_minutes, weekday, schedule):
    if isinstance(weekday, bool) or not isinstance(weekday, int) or not 0 <= weekday <= 6:
        raise IdleWindowError("weekday は 0（月曜）から 6（日曜）の整数にしてください")
    if not isinstance(schedule, list) or not schedule:
        raise IdleWindowError("idle_schedule は 1 件以上の配列にしてください")
    inside = False  # 誤りの検出のため、一致しても残りの枠を最後まで確かめる
    for slot in schedule:
        if not isinstance(slot, dict):
            raise IdleWindowError("idle_schedule の各要素は辞書にしてください")
        days = slot.get("days")
        if not isinstance(days, list) or not days or any(isinstance(d, bool) or not isinstance(d, int) or not 0 <= d <= 6 for d in days):
            raise IdleWindowError("days は 0〜6 の整数の配列にしてください")
        s, e = parse_hhmm(slot.get("start")), parse_hhmm(slot.get("end"))
        if s == e:
            raise IdleWindowError("開始と終了が同じ時刻です。時間帯を指定してください")
        if s < e:
            hit = weekday in days and s <= now_minutes < e
        else:  # 日またぎ: 開始の日の夜と、その翌日の朝
            hit = (weekday in days and now_minutes >= s) or ((weekday - 1) % 7 in days and now_minutes < e)
        inside = inside or hit
    return inside


# {"責務":{"read_idle_seconds":"最終入力からの経過秒を読む。取れない環境では None"},
#  "処理":["xprintidle があれば 1 秒で打ち切って呼ぶ","出力が数でなければ None"],"戻り値":{"seconds":"経過秒または None"},
#  "副作用":{"外部":"xprintidle の実行（読むのは最終時刻だけ）"},"補足":"Windows・macOS・Wayland は read_idle_seconds_os（U512）が読む"}
def read_idle_seconds():
    exe = shutil.which("xprintidle")
    if not exe:
        return None
    try:
        out = subprocess.run([exe], capture_output=True, text=True, timeout=1, check=True).stdout.strip()
        return int(out) / 1000.0
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


# {"責務":{"_win_idle_seconds":"Windows で GetLastInputInfo から最終入力の経過秒を読む（入力の内容は読まない）"},
#  "処理":["ctypes で LASTINPUTINFO を作り user32.GetLastInputInfo を呼ぶ","kernel32.GetTickCount との差（ミリ秒）を秒にする"],
#  "戻り値":{"seconds":"経過秒。失敗時は例外（呼び出し側の read_safely 相当で None にする）"},"副作用":{"外部":"Windows の API を読むだけ"},
#  "補足":"実機は無いため、呼出しの試験は関数の差し替えで行う（実機での確認は未確定）"}
def _win_idle_seconds():
    import ctypes

    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

    info = LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(LASTINPUTINFO)
    if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
        raise OSError("GetLastInputInfo が失敗しました")
    return ((ctypes.windll.kernel32.GetTickCount() - info.dwTime) & 0xFFFFFFFF) / 1000.0


# {"責務":{"_default_run":"コマンドを 1 秒で打ち切って実行し、標準出力を返す（読取り用の既定の実行関数）"},
#  "引数":{"args":"コマンドと引数の配列"},"戻り値":{"out":"標準出力。コマンドが無い時は OSError"},"副作用":{"外部":"コマンドの実行（読むだけ）"}}
def _default_run(args):
    exe = shutil.which(args[0])
    if not exe:
        raise OSError(f"{args[0]} がありません")
    return subprocess.run([exe] + args[1:], capture_output=True, text=True, timeout=1, check=True).stdout


# {"責務":{"read_idle_seconds_os":"OS ごとに最終入力の経過秒を読む（U512。idle_reader の差し替え口に渡す）"},
#  "処理":["system が Windows なら GetLastInputInfo、Darwin なら ioreg の HIDIdleTime（ナノ秒）を読む","Linux は、Wayland のみ（WAYLAND_DISPLAY があり DISPLAY が無い）なら GNOME の IdleMonitor を gdbus で読む。それ以外は xprintidle（read_idle_seconds）","どれも読めない・例外・負の値・数でない値は None（呼び出し側が安全側で止める）"],
#  "引数":{"system":"platform.system() の値（省略時は実行中の OS）","env":"環境変数の辞書（省略時は os.environ）","run":"コマンドの標準出力を返す関数（省略時は実行する。試験で差し替える）","win_reader":"Windows の読取り関数（省略時は _win_idle_seconds）","linux_reader":"X11 の読取り関数（省略時は read_idle_seconds）"},
#  "戻り値":{"seconds":"経過秒または None"},"副作用":{"外部":"読取りだけ。入力の内容は読まない"},
#  "補足":"Wayland は共通の取得口が無く、GNOME 以外は None（未確定）。実際の Windows・macOS では未確認で、呼出しは差し替えで試験する"}
def read_idle_seconds_os(system=None, env=None, run=None, win_reader=None, linux_reader=None):
    import platform

    system = platform.system() if system is None else system
    env = os.environ if env is None else env
    run = run or _default_run
    try:
        if system == "Windows":
            value = (win_reader or _win_idle_seconds)()
        elif system == "Darwin":
            out = run(["ioreg", "-c", "IOHIDSystem"])
            m = re.search(r'"HIDIdleTime"\s*=\s*(\d+)', out)
            value = int(m.group(1)) / 1e9 if m else None
        elif system == "Linux":
            if env.get("WAYLAND_DISPLAY") and not env.get("DISPLAY"):
                out = run(["gdbus", "call", "--session", "--dest", "org.gnome.Mutter.IdleMonitor",
                           "--object-path", "/org/gnome/Mutter/IdleMonitor/Core",
                           "--method", "org.gnome.Mutter.IdleMonitor.GetIdletime"])
                m = re.search(r"uint64\s+(\d+)", out)
                value = int(m.group(1)) / 1000.0 if m else None
            else:
                value = (linux_reader or read_idle_seconds)()
        else:
            value = None
    except Exception:  # 読取りの失敗は取れなかったものとして安全側（停止）に倒す
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        return None
    return float(value)


# {"責務":{"parse_macos_locked":"macOS の ioreg 出力から画面ロックの有無を取り出す純関数（U610）"},
#  "処理":["CGSSessionScreenIsLocked の行を探す","値が Yes・1・true なら True、No・0・false なら False"],
#  "引数":{"text":"`ioreg -r -d1 -c IOUserClient` 形式の出力"},"戻り値":{"locked":"True・False。項目が無い・読めない時は None"},
#  "補足":"項目が無い時は未ロックの可能性もあるが、安全側のため None（decide が停止）"}
def parse_macos_locked(text):
    if not isinstance(text, str):
        return None
    m = re.search(r'"?CGSSessionScreenIsLocked"?\s*=\s*(\w+)', text)
    if not m:
        return None
    return {"yes": True, "1": True, "true": True, "no": False, "0": False, "false": False}.get(m.group(1).lower())


# {"責務":{"parse_macos_cpu":"macOS の top 出力から CPU 使用率（100 - idle）を取り出す純関数（U610）"},
#  "引数":{"text":"`top -l 1 -n 0` の出力"},"戻り値":{"percent":"0〜100 の数。CPU usage 行が無い・不正なら None"}}
def parse_macos_cpu(text):
    if not isinstance(text, str):
        return None
    m = re.search(r"CPU usage:.*?([0-9]+(?:\.[0-9]+)?)%\s*idle", text)
    if not m:
        return None
    return max(0.0, min(100.0, 100.0 - float(m.group(1))))


# {"責務":{"parse_windows_locked":"Windows の tasklist 出力から画面ロックの有無を取り出す純関数（U611）"},
#  "処理":["出力に LogonUI.exe の行があればロック中（True）","tasklist の出力として読めるのに無ければ False"],
#  "引数":{"text":"`tasklist` の出力"},"戻り値":{"locked":"True・False。空文字・文字列でない時は None"}}
def parse_windows_locked(text):
    if not isinstance(text, str) or not text.strip():
        return None
    return bool(re.search(r"(?im)^\s*\"?logonui\.exe\b", text))


# {"責務":{"parse_windows_cpu":"PowerShell Get-Counter の値の出力から CPU 使用率を取り出す純関数（U611）"},
#  "処理":["`\\Processor(_Total)\\% Processor Time` の値（-Raw や Select -Expand の数値行、または CounterSamples の CookedValue 行）を探す","0〜100 に収める"],
#  "引数":{"text":"Get-Counter の出力"},"戻り値":{"percent":"0〜100 の数。数が無い・不正なら None"}}
def parse_windows_cpu(text):
    if not isinstance(text, str):
        return None
    m = re.search(r"CookedValue\s*:\s*(-?[0-9]+(?:[.,][0-9]+)?)", text)
    if not m:
        m = re.search(r"^\s*(-?[0-9]+(?:[.,][0-9]+)?)\s*$", text, re.M)
    if not m:
        return None
    value = float(m.group(1).replace(",", "."))
    if value < 0 or value > 100.5:
        return None
    return min(100.0, value)


# {"責務":{"_run_os_command":"OS 別の読取りコマンドを実行して標準出力を返す（run 省略時。timeout 付き）"},
#  "引数":{"args":"コマンドと引数の配列","timeout":"打ち切りの秒"},"戻り値":{"out":"標準出力。コマンドが無い・失敗は例外"},"副作用":{"外部":"コマンドの実行（読むだけ）"}}
def _run_os_command(args, timeout):
    exe = shutil.which(args[0])
    if not exe:
        raise OSError(f"{args[0]} がありません")
    return subprocess.run([exe] + args[1:], capture_output=True, text=True, timeout=timeout, check=True).stdout


# {"責務":{"_read_os_text":"コマンドを実行して出力を parse に渡す。失敗は None（U610・U611）"},
#  "引数":{"args":"コマンドの配列","parse":"出力の解析関数","run":"出力を返す関数（省略時は timeout 付きで実行。試験で差し替える）","timeout":"秒"},
#  "戻り値":{"value":"parse の結果、または None"}}
def _read_os_text(args, parse, run=None, timeout=3):
    try:
        out = run(args) if run else _run_os_command(args, timeout)
        return parse(out)
    except Exception:  # 読取りの失敗は取れなかったものとして None（安全側）
        return None


# {"責務":{"read_screen_locked_macos":"macOS で画面ロックを ioreg で読む（U610）"},
#  "引数":{"run":"出力を返す関数（省略時は実行）"},"戻り値":{"locked":"True・False・None"},"副作用":{"外部":"ioreg の実行（読むだけ）"},"補足":"実機は未確認"}
def read_screen_locked_macos(run=None):
    return _read_os_text(["ioreg", "-r", "-d1", "-c", "IOUserClient"], parse_macos_locked, run)


# {"責務":{"read_cpu_percent_macos":"macOS で CPU 使用率を top で読む（U610）"},
#  "引数":{"run":"出力を返す関数（省略時は実行）"},"戻り値":{"percent":"0〜100 または None"},"副作用":{"外部":"top の実行（読むだけ）"},"補足":"実機は未確認。top は 1 回の標本で数秒かかるため timeout は 5 秒"}
def read_cpu_percent_macos(run=None):
    return _read_os_text(["top", "-l", "1", "-n", "0"], parse_macos_cpu, run, timeout=5)


# {"責務":{"read_screen_locked_windows":"Windows で画面ロックを tasklist で読む（U611）"},
#  "引数":{"run":"出力を返す関数（省略時は実行）"},"戻り値":{"locked":"True・False・None"},"副作用":{"外部":"tasklist の実行（読むだけ）"},"補足":"実機は未確認"}
def read_screen_locked_windows(run=None):
    return _read_os_text(["tasklist"], parse_windows_locked, run)


# {"責務":{"read_cpu_percent_windows":"Windows で CPU 使用率を PowerShell の Get-Counter で読む（U611）"},
#  "引数":{"run":"出力を返す関数（省略時は実行）"},"戻り値":{"percent":"0〜100 または None"},"副作用":{"外部":"powershell の実行（読むだけ）"},"補足":"実機は未確認。起動が遅いため timeout は 8 秒"}
def read_cpu_percent_windows(run=None):
    cmd = ["powershell", "-NoProfile", "-Command",
           "(Get-Counter '\\Processor(_Total)\\% Processor Time').CounterSamples[0].CookedValue"]
    return _read_os_text(cmd, parse_windows_cpu, run, timeout=8)


# {"責務":{"read_screen_locked":"Linux で画面がロック中かを読む（U506。decide の locked の既定の読取り）"},
#  "処理":["XDG_SESSION_ID が無ければ None","loginctl で LockedHint を 1 秒で打ち切って読む","yes は True、no は False、それ以外は None"],
#  "引数":{"env":"環境変数の辞書（省略時は os.environ）","run":"コマンドの標準出力を返す関数（省略時は loginctl の実行。試験で差し替える）"},
#  "戻り値":{"locked":"True・False・None（取れない時）"},"副作用":{"外部":"loginctl の実行（読むだけ）"},
#  "補足":"Windows・macOS は system で振り分け（U610・U611。実機は未確認）。読めない時は None で、decide が安全側（停止）に倒す"}
def read_screen_locked(env=None, run=None, system=None):
    import platform

    system = platform.system() if system is None else system
    if system == "Darwin":
        return read_screen_locked_macos(run=run)
    if system == "Windows":
        return read_screen_locked_windows(run=run)
    env = os.environ if env is None else env
    sid = env.get("XDG_SESSION_ID", "")
    if not sid or not re.fullmatch(r"[A-Za-z0-9_.-]+", sid):
        return None
    if run is None:
        exe = shutil.which("loginctl")
        if not exe:
            return None

        def run(args):
            return subprocess.run([exe] + args, capture_output=True, text=True, timeout=1, check=True).stdout
    try:
        out = run(["show-session", sid, "-p", "LockedHint", "--value"]).strip().lower()
    except (OSError, subprocess.SubprocessError):
        return None
    return {"yes": True, "no": False}.get(out)


# {"責務":{"_parse_cpu_line":"/proc/stat の先頭行から、全体の合計と待ち（idle+iowait）を取り出す"},
#  "引数":{"text":"/proc/stat の中身"},"戻り値":{"pair":"(合計, 待ち)。読めない時 None"}}
def _parse_cpu_line(text):
    if not isinstance(text, str):
        return None
    line = text.split("\n", 1)[0].split()
    if len(line) < 5 or line[0] != "cpu":
        return None
    try:
        nums = [int(x) for x in line[1:]]
    except ValueError:
        return None
    return sum(nums[:8]), nums[3] + (nums[4] if len(nums) > 4 else 0)


# {"責務":{"read_cpu_percent":"Linux で CPU 全体の使用率（0〜100）を、/proc/stat の 2 回の読みの差から求める（U506。decide の cpu_percent の既定の読取り）"},
#  "処理":["/proc/stat を読み、interval 秒待ってもう一度読む","合計と待ちの差から使用率を出す","どちらかが読めない・合計が増えない時は None"],
#  "引数":{"read":"/proc/stat の中身を返す関数（省略時はファイルを読む）","sleep":"待つ関数（省略時は time.sleep）","interval":"間隔の秒（既定 0.2）"},
#  "戻り値":{"percent":"0〜100 の数、または None"},"副作用":{"ファイル":"/proc/stat を読むだけ"},
#  "補足":"学習自身の使用分は除いていない（未確定）。Windows・macOS は system で振り分け（U610・U611。read 指定時は Linux の経路）"}
def read_cpu_percent(read=None, sleep=None, interval=0.2, system=None):
    import platform

    system = platform.system() if system is None else system
    if read is None and system == "Darwin":
        return read_cpu_percent_macos()
    if read is None and system == "Windows":
        return read_cpu_percent_windows()

    def default_read():
        try:
            with open("/proc/stat", "r", encoding="utf-8") as f:
                return f.read()
        except OSError:
            return None

    read = read or default_read
    sleep = sleep or time.sleep
    try:
        first = _parse_cpu_line(read())
        if first is None:
            return None
        sleep(interval)
        second = _parse_cpu_line(read())
    except Exception:  # 読取りの失敗は取れなかったものとして扱う
        return None
    if second is None:
        return None
    total, idle = second[0] - first[0], second[1] - first[1]
    if total <= 0 or idle < 0:
        return None
    return max(0.0, min(100.0, 100.0 * (total - idle) / total))


# {"責務":{"decide":"時刻と検知値から、走らせてよいかと理由を返す（時刻・検知値は引数。試験で固定できる）"},
#  "処理":["無効なら制約なし","時間帯の外なら停止","画面ロックの読取りがあれば、ロック中は走らせる・取れなければ停止する","最終入力の検知が取れない時は、明示の許可と時間帯がある時だけ走らせる。それ以外は安全側で停止","無音が閾値未満なら停止","CPU の読取りがあれば、取れない時は停止、上限以上なら停止する"],
#  "引数":{"cfg":"idle_enabled・idle_window_start・idle_window_end・idle_threshold_seconds・idle_allow_without_detection・idle_cpu_threshold_percent","now_minutes":"0 時からの分","idle_seconds":"最終入力からの経過秒（取れない時 None）",
#         "locked":"画面がロック中か（真偽値）。None は取れなかった。UNUSED は読まない（既定）","cpu_percent":"他のプロセスの CPU 使用率（0〜100）。None は取れなかった。UNUSED は読まない（既定）",
#         "weekday":"曜日（0=月曜）。idle_schedule がある時だけ使う（省略時は現在の曜日）","resuming":"停止中からの再開の判定か。真なら idle_resume_wait_seconds を閾値に足す（U513。既定 0 で従来どおり）"},
#  "戻り値":{"result":"run（bool）と reason（disabled・outside_window・resume_wait・no_detection・window_only・locked・user_active・cpu_busy・idle）"},
#  "エラー":{"IdleWindowError":"設定の型や時刻の誤り、読取り値の型の誤り"}}
def decide(cfg, now_minutes, idle_seconds, locked=UNUSED, cpu_percent=UNUSED, weekday=None, resuming=False):
    enabled = cfg.get("idle_enabled", False)
    if not isinstance(enabled, bool):
        raise IdleWindowError("idle_enabled は真偽値にしてください")
    if not enabled:
        return {"run": True, "reason": "disabled"}
    start, end = cfg.get("idle_window_start", ""), cfg.get("idle_window_end", "")
    has_window = bool(start or end)
    if has_window and not (start and end):
        raise IdleWindowError("idle_window_start と idle_window_end は両方指定してください")
    if has_window and not in_window(now_minutes, start, end):
        return {"run": False, "reason": "outside_window"}
    # 曜日ごとの時間帯（U513）。既定は無く、あれば上の時間帯と両方を満たす時だけ走らせる
    schedule = cfg.get("idle_schedule")
    if schedule is not None:
        has_window = True
        if weekday is None:
            weekday = datetime.datetime.now().weekday()
        if not in_schedule(now_minutes, weekday, schedule):
            return {"run": False, "reason": "outside_window"}
    wait = cfg.get("idle_resume_wait_seconds", 0)
    if isinstance(wait, bool) or not isinstance(wait, (int, float)) or wait < 0:
        raise IdleWindowError("idle_resume_wait_seconds は 0 以上の数にしてください")
    if locked is not UNUSED:
        # 画面ロックは「操作していない」の補助。取れない時は安全側で止める
        if locked is None:
            return {"run": False, "reason": "no_detection"}
        if not isinstance(locked, bool):
            raise IdleWindowError("locked は真偽値か null にしてください")
        if locked:
            return {"run": True, "reason": "locked"}
    threshold = cfg.get("idle_threshold_seconds", IDLE_DEFAULT_SECONDS)
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)) or threshold < 0:
        raise IdleWindowError("idle_threshold_seconds は 0 以上の数にしてください")
    if idle_seconds is None:
        if cfg.get("idle_allow_without_detection", False) is True and has_window:
            return {"run": True, "reason": "window_only"}
        return {"run": False, "reason": "no_detection"}
    if isinstance(idle_seconds, bool) or not isinstance(idle_seconds, (int, float)) or idle_seconds < 0:
        raise IdleWindowError("idle_seconds は 0 以上の数か null にしてください")
    if idle_seconds < threshold:
        return {"run": False, "reason": "user_active"}
    if resuming and idle_seconds < threshold + wait:  # 頻繁な停止・再開を避けるため、再開は閾値より長く待つ
        return {"run": False, "reason": "resume_wait"}
    if cpu_percent is UNUSED:
        return {"run": True, "reason": "idle"}
    if cpu_percent is None:
        return {"run": False, "reason": "no_detection"}
    cpu_limit = cfg.get("idle_cpu_threshold_percent", CPU_DEFAULT_PERCENT)
    if isinstance(cpu_limit, bool) or not isinstance(cpu_limit, (int, float)) or not 0 <= cpu_limit <= 100:
        raise IdleWindowError("idle_cpu_threshold_percent は 0 から 100 の数にしてください")
    if isinstance(cpu_percent, bool) or not isinstance(cpu_percent, (int, float)) or not 0 <= cpu_percent <= 100:
        raise IdleWindowError("cpu_percent は 0 から 100 の数か null にしてください")
    return {"run": False, "reason": "cpu_busy"} if cpu_percent >= cpu_limit else {"run": True, "reason": "idle"}


# 印の内容。利用者が立てた印は従来の内容（pause）のまま、窓が立てた印は由来を書き足す。
#  存在だけを見る既存の判定（resources.pause_requested）は変えない。
USER_MARK_BODY = b"pause\n"
WINDOW_MARK_BODY = b"pause\norigin=idle_window\n"
WINDOW_MARK_TAG = b"origin=idle_window"
ORIGINS = ("user", "window")


# {"責務":{"_mark_origin":"印の由来を返す。窓の由来が書かれていれば window、それ以外（利用者の印・古い印・読めない印）は user"},
#  "処理":["印の内容を読む。読めなければ安全側に user を返す","窓の由来の印の目印があれば window、無ければ user を返す"],
#  "引数":{"pause_file":"印のパス（存在する前提）"},
#  "戻り値":{"origin":"user または window"},
#  "補足":"読めない時に user とするのは、利用者の印を窓が外さないための安全側の既定"}
def _mark_origin(pause_file):
    try:
        with open(pause_file, "rb") as f:
            body = f.read()
    except OSError:
        return "user"  # 読めない印は利用者の印として扱い、窓は外さない
    return "window" if WINDOW_MARK_TAG in body else "user"


# {"責務":{"apply_pause":"走らせない時は pause_file を立て、走らせる時は外す。印の由来（origin）で外してよいかを決める"},
#  "処理":["origin が user か window でなければ拒否する","印が無い時は、走らせない時だけ由来の内容で作る","印が有る時に走らせない場合: 利用者の要求で窓の印なら利用者の印に書き換える（利用者の停止を窓の印で失わせない）。それ以外は何もしない","印が有る時に走らせる場合: 利用者の要求なら外す。窓の要求は窓の印だけ外し、利用者の印は残す（kept）"],
#  "引数":{"pause_file":"印のパス（空文字は使わない）","run":"走らせてよいか","origin":"要求元。user（利用者・既定）か window（idle 窓の判定）"},
#  "戻り値":{"action":"created・removed・relabeled・kept・unchanged"},
#  "副作用":{"ファイル":"印を atomic_write で作る、書き換える、または消す"},
#  "エラー":{"IdleWindowError":"パスが空、origin が誤り、または書けない時"},
#  "補足":"既定の user は従来どおり、走らせる時に印を何でも外す（利用者の再開）。窓は自分の印だけ外すので、利用者の印は窓の判定の後も残る"}
def apply_pause(pause_file, run, origin="user"):
    if not isinstance(pause_file, str) or not pause_file:
        raise IdleWindowError("pause_file を指定してください")
    if origin not in ORIGINS:
        raise IdleWindowError("origin は user か window にしてください")
    present = resources.pause_requested(pause_file)
    try:
        if run:
            if not present:
                return "unchanged"
            # 窓は、利用者の印（利用者が立てた停止）を外さない
            if origin == "window" and _mark_origin(pause_file) == "user":
                return "kept"
            os.remove(pause_file)
            return "removed"
        if not present:
            atomic_io.atomic_write(pause_file, WINDOW_MARK_BODY if origin == "window" else USER_MARK_BODY)
            return "created"
        # 利用者の停止要求は、窓の印を利用者の印に書き換える（窓が後で外してしまわないように）
        if origin == "user" and _mark_origin(pause_file) == "window":
            atomic_io.atomic_write(pause_file, USER_MARK_BODY)
            return "relabeled"
    except OSError as e:
        raise IdleWindowError(f"pause_file を操作できません: {e}")
    return "unchanged"


# {"責務":{"read_safely":"読取り関数を呼び、例外や型の違う値は取れなかった（None）として返す"},
#  "処理":["関数を呼ぶ。例外は None にする","kind が bool なら真偽値だけ残す","kind が seconds なら 0 以上の数、percent なら 0〜100 の数だけ残す","それ以外は None"],
#  "引数":{"reader":"引数なしで値を返す関数","kind":"bool・seconds（最終入力の経過秒）・percent（CPU 使用率）"},"戻り値":{"value":"読めた値または None"}}
def read_safely(reader, kind):
    try:
        v = reader()
    except Exception:  # 読取りの失敗は、取れなかったものとして安全側（停止）に倒す
        return None
    if kind == "bool":
        return v if isinstance(v, bool) else None
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if kind == "percent":
        return v if 0 <= v <= 100 else None
    return v if v >= 0 else None


# {"責務":{"idle_window_check":"設定を判定し、pause_file があれば印を操作して結果を返す（op: idle_window_check の本体）"},
#  "処理":["now（HH:MM）と idle_seconds が無ければ、現在時刻と読取り関数を使う（既定は read_idle_seconds）","locked・cpu_percent は、読取り関数があればそれで読み、無ければ req の値を使う（無ければ読まない。req の os_readers が真なら Linux の実読取りを使う。最終入力は OS ごとの読取り）","印が立っていれば再開の判定にする（idle_resume_wait_seconds）","decide の結果で apply_pause を呼ぶ"],
#  "引数":{"req":"enabled に加え decide の設定、now（任意）、idle_seconds（任意・null 可）、weekday（任意）、resuming（任意）、idle_schedule（任意）、idle_resume_wait_seconds（任意）、locked（任意）、cpu_percent（任意）、pause_file（任意）",
#         "idle_reader":"最終入力の秒数を返す関数（省略時は read_idle_seconds）","lock_reader":"画面ロックを真偽値で返す関数（省略時は読まない）","cpu_reader":"CPU 使用率（0〜100）を返す関数（省略時は読まない）"},
#  "戻り値":{"result":"run・reason・pause_action・idle_seconds・now・locked・cpu_percent を持つ辞書"},
#  "副作用":{"ファイル":"pause_file を指定した時だけ印を作る・消す"},"エラー":{"IdleWindowError":"設定・時刻・検知値の誤り"}}
def idle_window_check(req, idle_reader=None, lock_reader=None, cpu_reader=None):
    cfg = dict(req, idle_enabled=req.get("enabled"))
    if "now" in req:
        now_min = parse_hhmm(req["now"])
    else:
        t = datetime.datetime.now()
        now_min = t.hour * 60 + t.minute
    if "idle_seconds" in req:
        idle = req["idle_seconds"]
    else:
        use_os = req.get("os_readers", False) is True
        # os_readers が真で差し替えが無い時は、OS ごとの読取り（U512）を使う。既定は従来の xprintidle
        idle = read_safely(idle_reader or (read_idle_seconds_os if use_os else read_idle_seconds), "seconds")
    # os_readers が真の時だけ、読取り関数と req の値が無い項目に Linux の実読取りを使う（既定は従来どおり読まない）
    use_os = req.get("os_readers", False) is True
    if lock_reader is None and use_os and "locked" not in req:
        lock_reader = read_screen_locked
    if cpu_reader is None and use_os and "cpu_percent" not in req:
        cpu_reader = read_cpu_percent
    if lock_reader is not None:
        locked = read_safely(lock_reader, "bool")
    else:
        locked = req["locked"] if "locked" in req else UNUSED
    if cpu_reader is not None:
        cpu = read_safely(cpu_reader, "percent")
    else:
        cpu = req["cpu_percent"] if "cpu_percent" in req else UNUSED
    pause_file = req.get("pause_file", "")
    # 印が立っている間は停止中なので、再開の判定にする（req の resuming で明示もできる）
    resuming = req["resuming"] if isinstance(req.get("resuming"), bool) else bool(pause_file and resources.pause_requested(pause_file))
    weekday = req.get("weekday")
    out = decide(cfg, now_min, idle, locked, cpu, weekday, resuming)
    # 無効の時は印に触れない（利用者が手で立てた印を消さないため）
    # 窓の判定は自分が立てた印だけを外す（利用者の印は残す。U1317）
    out["pause_action"] = apply_pause(pause_file, out["run"], origin="window") if pause_file and out["reason"] != "disabled" else "none"
    out["idle_seconds"], out["now"] = idle, "%02d:%02d" % divmod(now_min, 60)
    out["locked"] = None if locked is UNUSED else locked
    out["cpu_percent"] = None if cpu is UNUSED else cpu
    return out
