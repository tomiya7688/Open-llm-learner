# 時間枠ごとの分割実行の判定（U573）。枠の中は走らせ、終わりの手前でチェックポイントを保存して止め、次の枠で resume する。
# {"責務":{"module":"時間枠（idle_window の窓・曜日の枠）に対する、開始・再開・続行・保存して停止・待機・完了の判定と、枠あたりのステップ数の見積もり（すべて純粋関数）"},
#  "処理":["remaining_seconds: 現在の枠の残り秒を返す","decide_slice: 次にすべき動作を決める","steps_for_slice: 残り秒で進められるステップ数を返す"],
#  "副作用":"なし（時刻・進捗は引数で受け取り、ファイル・OS は読まない）",
#  "補足":"チェックポイントの保存・読込（trainer.py の save_checkpoint・resume）と退避（spill.py）への接続は、別の単位で行う（設計書 user-profiles.md の U573 を参照）"}
import headroom

SCAN_LIMIT_MINUTES = 7 * 24 * 60  # 残りを数える時に先を見る上限（1 週間分）
DEFAULT_MARGIN_SECONDS = 60.0  # 枠の終わりの手前で保存に入る余裕の秒。初期値で実測の根拠は無い（未確定）
ACTIONS = ("start", "resume", "run", "save_and_stop", "wait", "done")


# {"責務":{"_positive":"正の有限な数だけを通す（真偽値・0・負・数でない値は拒否）"},
#  "引数":{"value":"検査する値","name":"エラー文に使う名前"},"戻り値":{"value":"float にした値"},"エラー":{"ValueError":"正の数でない時"}}
def _positive(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not value > 0 or value == float("inf"):
        raise ValueError(f"{name} は 0 より大きい数にしてください")
    return float(value)


# {"責務":{"remaining_seconds":"今の時刻から、枠が連続して続く残り秒を返す（枠の外は 0。枠が無制限なら None）"},
#  "処理":["headroom.window_state（既存の窓の判定）で今が枠の中かを見る","外なら 0","1 分ずつ先へ進め、外に出るまでの分を数える。曜日も日をまたぐごとに進める","上限（1 週間）まで外に出なければ None（実質無制限）"],
#  "引数":{"cfg":"学習設定（idle_*）","now_minutes":"0 時からの分","weekday":"曜日（0=月曜。idle_schedule がある時だけ必須）"},
#  "戻り値":{"seconds":"残り秒（60 の倍数）、0、または None"},"エラー":{"IdleWindowError":"窓の形式の誤り"}}
def remaining_seconds(cfg, now_minutes, weekday=None):
    if not headroom.window_state(cfg, now_minutes, weekday):
        return 0
    minutes = 0
    while minutes < SCAN_LIMIT_MINUTES:
        minutes += 1
        total = now_minutes + minutes
        wd = None if weekday is None else (weekday + total // 1440) % 7
        if not headroom.window_state(cfg, total % 1440, wd):
            return minutes * 60
    return None


# {"責務":{"steps_for_slice":"残り秒の中で進められるステップ数を返す（保存の余裕を引く）"},
#  "引数":{"remaining":"残り秒（None は無制限）","seconds_per_step":"1 ステップの秒（0 以下は拒否）","margin_seconds":"保存に残す秒（0 以上）","steps_left":"残りのステップ数"},
#  "戻り値":{"steps":"0 以上、steps_left 以下。無制限なら steps_left"},"エラー":{"ValueError":"秒・余裕・残りの誤り"}}
def steps_for_slice(remaining, seconds_per_step, margin_seconds, steps_left):
    sps = _positive(seconds_per_step, "seconds_per_step")
    if isinstance(margin_seconds, bool) or not isinstance(margin_seconds, (int, float)) or margin_seconds < 0:
        raise ValueError("margin_seconds は 0 以上の数にしてください")
    if isinstance(steps_left, bool) or not isinstance(steps_left, int) or steps_left < 0:
        raise ValueError("steps_left は 0 以上の整数にしてください")
    if remaining is None:
        return steps_left
    return min(steps_left, max(0, int((remaining - margin_seconds) // sps)))


# {"責務":{"decide_slice":"時間枠に対して次の動作を決める純粋関数（U573）"},
#  "処理":["完了（steps_done が total_steps 以上）なら done","枠の外なら wait。メモリに載せず退避する（evict 真）","枠の中で、残りが余裕以下なら save_and_stop（チェックポイントを保存して止め、退避する）","枠の中で steps_this_slice が 0 でも、残りが余裕を超えれば 1 ステップは進める見込みとして扱わず save_and_stop","それ以外は、チェックポイントが無ければ start、あり進捗が 0 より大きければ resume、走行中（running 真）なら run"],
#  "引数":{"cfg":"学習設定（idle_*）","now_minutes":"0 時からの分","weekday":"曜日","steps_done":"完了したステップ数","total_steps":"全ステップ数（1 以上）","has_checkpoint":"再開できるチェックポイントがあるか","running":"今走行中か","seconds_per_step":"1 ステップの秒（0 以下は拒否）","margin_seconds":"保存に残す秒","slice_seconds":"枠の長さの上限の秒（任意。0 や負は拒否。窓が無制限の時の 1 回の長さにも使う）"},
#  "戻り値":{"decision":"action・steps_this_slice・remaining_seconds・evict・reason を持つ辞書"},
#  "エラー":{"ValueError":"秒・枠の長さ・ステップ数の誤り","IdleWindowError":"窓の誤り"},
#  "補足":"窓の外では何も読み込まない（evict 真）。再開は trainer.py の既存の resume の経路に渡す（接続は別の単位）"}
def decide_slice(cfg, now_minutes, weekday=None, steps_done=0, total_steps=1, has_checkpoint=False, running=False,
                 seconds_per_step=1.0, margin_seconds=DEFAULT_MARGIN_SECONDS, slice_seconds=None):
    for name, v, low in (("steps_done", steps_done, 0), ("total_steps", total_steps, 1)):
        if isinstance(v, bool) or not isinstance(v, int) or v < low:
            raise ValueError(f"{name} は {low} 以上の整数にしてください")
    if slice_seconds is not None:
        slice_seconds = _positive(slice_seconds, "slice_seconds")
    out = {"action": "run", "steps_this_slice": 0, "remaining_seconds": None, "evict": False, "reason": None}
    left = total_steps - steps_done
    if left <= 0:
        out.update(action="done", reason="finished")
        return out
    remaining = remaining_seconds(cfg, now_minutes, weekday)
    if remaining == 0:
        out.update(action="wait", remaining_seconds=0, evict=True, reason="outside_window")
        return out
    if slice_seconds is not None and (remaining is None or slice_seconds < remaining):
        remaining = slice_seconds
    out["remaining_seconds"] = remaining
    steps = steps_for_slice(remaining, seconds_per_step, margin_seconds, left)
    out["steps_this_slice"] = steps
    if steps <= 0:
        out.update(action="save_and_stop", evict=True, reason="window_ending")
        return out
    if running:
        out.update(action="run", reason="inside_window")
    elif has_checkpoint and steps_done > 0:
        out.update(action="resume", reason="resume_next_slice")
    else:
        out.update(action="start", reason="first_slice")
    return out
