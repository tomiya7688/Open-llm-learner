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


# {"責務":{"read_idle_seconds":"最終入力からの経過秒を読む。取れない環境では None"},
#  "処理":["xprintidle があれば 1 秒で打ち切って呼ぶ","出力が数でなければ None"],"戻り値":{"seconds":"経過秒または None"},
#  "副作用":{"外部":"xprintidle の実行（読むのは最終時刻だけ）"},"補足":"Windows・macOS・Wayland の取得は未実装（未確定）"}
def read_idle_seconds():
    exe = shutil.which("xprintidle")
    if not exe:
        return None
    try:
        out = subprocess.run([exe], capture_output=True, text=True, timeout=1, check=True).stdout.strip()
        return int(out) / 1000.0
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


# {"責務":{"read_screen_locked":"Linux で画面がロック中かを読む（U506。decide の locked の既定の読取り）"},
#  "処理":["XDG_SESSION_ID が無ければ None","loginctl で LockedHint を 1 秒で打ち切って読む","yes は True、no は False、それ以外は None"],
#  "引数":{"env":"環境変数の辞書（省略時は os.environ）","run":"コマンドの標準出力を返す関数（省略時は loginctl の実行。試験で差し替える）"},
#  "戻り値":{"locked":"True・False・None（取れない時）"},"副作用":{"外部":"loginctl の実行（読むだけ）"},
#  "補足":"Windows・macOS は未実装。読めない時は None で、decide が安全側（停止）に倒す"}
def read_screen_locked(env=None, run=None):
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
#  "補足":"学習自身の使用分は除いていない（未確定）。Windows・macOS は未実装"}
def read_cpu_percent(read=None, sleep=None, interval=0.2):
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
#         "locked":"画面がロック中か（真偽値）。None は取れなかった。UNUSED は読まない（既定）","cpu_percent":"他のプロセスの CPU 使用率（0〜100）。None は取れなかった。UNUSED は読まない（既定）"},
#  "戻り値":{"result":"run（bool）と reason（disabled・outside_window・no_detection・window_only・locked・user_active・cpu_busy・idle）"},
#  "エラー":{"IdleWindowError":"設定の型や時刻の誤り、読取り値の型の誤り"}}
def decide(cfg, now_minutes, idle_seconds, locked=UNUSED, cpu_percent=UNUSED):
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


# {"責務":{"apply_pause":"走らせない時は pause_file を立て、走らせる時は外す"},
#  "引数":{"pause_file":"印のパス（空文字は使わない）","run":"走らせてよいか"},
#  "戻り値":{"action":"created・removed・unchanged"},"副作用":{"ファイル":"印を atomic_write で作る、または消す"},
#  "エラー":{"IdleWindowError":"パスが空、または書けない時"}}
def apply_pause(pause_file, run):
    if not isinstance(pause_file, str) or not pause_file:
        raise IdleWindowError("pause_file を指定してください")
    present = resources.pause_requested(pause_file)
    try:
        if run and present:
            os.remove(pause_file)
            return "removed"
        if not run and not present:
            atomic_io.atomic_write(pause_file, b"pause\n")
            return "created"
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
#  "処理":["now（HH:MM）と idle_seconds が無ければ、現在時刻と読取り関数を使う（既定は read_idle_seconds）","locked・cpu_percent は、読取り関数があればそれで読み、無ければ req の値を使う（無ければ読まない。req の os_readers が真なら Linux の実読取りを使う）","decide の結果で apply_pause を呼ぶ"],
#  "引数":{"req":"enabled に加え decide の設定、now（任意）、idle_seconds（任意・null 可）、locked（任意）、cpu_percent（任意）、pause_file（任意）",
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
        idle = read_safely(idle_reader or read_idle_seconds, "seconds")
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
    out = decide(cfg, now_min, idle, locked, cpu)
    pause_file = req.get("pause_file", "")
    # 無効の時は印に触れない（利用者が手で立てた印を消さないため）
    out["pause_action"] = apply_pause(pause_file, out["run"]) if pause_file and out["reason"] != "disabled" else "none"
    out["idle_seconds"], out["now"] = idle, "%02d:%02d" % divmod(now_min, 60)
    out["locked"] = None if locked is UNUSED else locked
    out["cpu_percent"] = None if cpu is UNUSED else cpu
    return out
