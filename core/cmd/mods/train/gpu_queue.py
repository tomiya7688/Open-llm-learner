# 社内 GPU サーバーの学習の順番待ち（待ち行列）と占有（U944）。利用者を指定した学習だけが使い、一般の人（利用者なし）は使わない。
# {"責務":{"module":"先入れ先出しの待ち行列と、GPU を 1 件だけ占有する記録を、1 つの JSON ファイルで管理する"},
#  "処理":["状態は 1 つの JSON（holder は占有者 1 人か null、waiting は待ちの利用者名の一覧）","読み書きは fcntl.flock で一続きにする（audit_log と同じ錠の方式）","取れるのは、占有が空いていて待ちの先頭の人だけ","占有者の記録が RESIDUE_HOURS 時間を過ぎたら期限切れとして、次の人が取れる（異常終了の残骸）"],
#  "副作用":{"ファイル":"指定の JSON を読み書きする（新しいフォルダや別ファイルは作らない。status は読むだけ）"},
#  "補足":"保存先は環境変数 OLL_SERVE_QUEUE_FILE（serve_main が読む）。無ければ待ち行列を使わない（今と同じ）。トークンは扱わず、利用者名と位置だけを状態に持つ"}
import datetime
import fcntl
import json
import os

import tokens
import wait_estimate

QUEUE_ENV = "OLL_SERVE_QUEUE_FILE"  # 待ち行列の JSON のパス。無ければ待ち行列を使わない（U944）
WAIT_OP = "/queue/train"  # 順番待ちで返した事実を残す操作名。1 日の学習の開始回数からは差し引く（U945 と合わせる）
RESIDUE_HOURS = 6  # 占有者の記録の期限（時間）。異常終了の残骸はこの時間の経過で期限切れにする
_TIME_FMT = "%Y-%m-%dT%H:%M:%SZ"  # 占有の時刻の書式（UTC・秒）


# {"責務":{"GpuQueueError":"待ち行列の状態が読めない・形が不正・利用者名が不正を表す例外"}}
class GpuQueueError(ValueError):
    pass


# {"責務":{"_now_utc":"基準の時刻を UTC の aware な日時で返す"},"引数":{"now":"基準の時刻（省略時は今）"},"戻り値":{"now":"UTC の日時"},"エラー":"なし"}
def _now_utc(now=None):
    if now is None:
        return datetime.datetime.now(datetime.timezone.utc)
    if now.tzinfo is None:
        return now.replace(tzinfo=datetime.timezone.utc)
    return now.astimezone(datetime.timezone.utc)


# {"責務":{"_check_user":"利用者名の形を検査する"},"引数":{"user":"利用者名"},"戻り値":{"ok":"なし（誤りなら例外）"},"エラー":{"GpuQueueError":"文字列でない・名前の形が不正"}}
def _check_user(user):
    if not isinstance(user, str) or not tokens.NAME_RE.match(user):
        raise GpuQueueError("利用者名の形が不正です")


# {"責務":{"_check_iters":"反復数の形を検査する（None は未指定として通す）"},
#  "引数":{"iters":"反復数（無ければ None）"},"戻り値":{"iters":"検査済みの反復数（None のまま）"},
#  "エラー":{"GpuQueueError":"整数でない・負・真偽値（ValueError の一種）"}}
def _check_iters(iters):
    if iters is None:
        return None
    if isinstance(iters, bool) or not isinstance(iters, int) or iters < 0:
        raise GpuQueueError("反復数は 0 以上の整数にしてください")
    return iters


# {"責務":{"_iters_of":"状態から利用者ごとの反復数の表を取り出す（無ければ空の表）"},"引数":{"state":"状態の辞書"},
#  "戻り値":{"table":"利用者名から反復数への辞書"},"エラー":"なし"}
def _iters_of(state):
    return state.get("iters") or {}


# {"責務":{"_set_iters":"利用者の反復数を表に入れる（None なら外す）。元の表は変えない"},
#  "引数":{"table":"反復数の表","user":"利用者名","iters":"反復数（None なら外す）"},
#  "戻り値":{"table":"新しい表"},"副作用":"なし","エラー":"なし"}
def _set_iters(table, user, iters):
    table = dict(table)
    if iters is None:
        table.pop(user, None)
    else:
        table[user] = iters
    return table


# {"責務":{"_empty":"空の状態（占有なし・待ちなし）を作る"},"戻り値":{"state":"version・holder・waiting を持つ辞書"},"エラー":"なし"}
def _empty():
    return {"version": 1, "holder": None, "waiting": []}


# {"責務":{"_open_locked":"状態ファイルを開き、排他の錠を取る（create が真なら無ければ作る）"},
#  "引数":{"path":"状態ファイルのパス","create":"無ければ作るか"},"戻り値":{"fd":"錠を取ったファイル記述子（None は無い時）"},
#  "副作用":{"ファイル":"create が真の時だけ空のファイルを作る","ロック":"flock の排他錠を取る（呼び出し側が閉じる）"},
#  "エラー":{"GpuQueueError":"開けない・錠を取れない"}}
def _open_locked(path, create=True):
    flags = os.O_RDWR | (os.O_CREAT if create else 0)
    try:
        fd = os.open(path, flags, 0o600)
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise GpuQueueError(f"待ち行列の状態を開けません: {exc.strerror}")
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)  # 複数のプロセス・スレッドの読み書きを一続きにする
    except OSError as exc:
        os.close(fd)
        raise GpuQueueError(f"待ち行列の錠を取れません: {exc.strerror}")
    return fd


# {"責務":{"_read_state":"錠の中で状態を読み、形を検査する（空のファイルは空の状態）"},
#  "引数":{"fd":"錠を取った記述子（None は空の状態として扱う）"},"戻り値":{"state":"検査済みの状態の辞書"},
#  "副作用":{"ファイル":"読むだけ"},"エラー":{"GpuQueueError":"JSON として読めない・形が不正（安全側で止める）"}}
def _read_state(fd):
    if fd is None:
        return _empty()
    os.lseek(fd, 0, os.SEEK_SET)
    chunks = []
    while True:
        chunk = os.read(fd, 65536)
        if not chunk:
            break
        chunks.append(chunk)
    raw = b"".join(chunks)
    if not raw.strip():
        return _empty()
    try:
        doc = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise GpuQueueError("待ち行列の状態が壊れています。管理者に連絡してください")
    waiting = doc.get("waiting") if isinstance(doc, dict) else None
    holder = doc.get("holder") if isinstance(doc, dict) else None
    if not isinstance(doc, dict) or doc.get("version") != 1 or not isinstance(waiting, list):
        raise GpuQueueError("待ち行列の状態の形が不正です")
    for name in waiting:
        _check_user(name)
    if holder is not None:
        if not isinstance(holder, dict) or not isinstance(holder.get("acquired_at"), str):
            raise GpuQueueError("待ち行列の占有の形が不正です")
        _check_user(holder.get("user"))
    iters = doc.get("iters", {})  # 任意項目。無い旧形式の状態は空の表として扱う
    if not isinstance(iters, dict):
        raise GpuQueueError("待ち行列の状態の形が不正です")
    for name, n in iters.items():
        _check_user(name)
        _check_iters(n)
    return {"version": 1, "holder": holder, "waiting": list(waiting), "iters": dict(iters)}


# {"責務":{"_write_state":"錠の中で状態を書き戻す（切り詰めてから書き、fsync する）"},
#  "引数":{"fd":"錠を取った記述子","state":"書く状態の辞書"},"戻り値":{"ok":"なし"},
#  "副作用":{"ファイル":"同じファイルの中身を置き換える（置き換えで inode を変えないため錠が効き続ける）"},"エラー":{"GpuQueueError":"書けない"}}
def _write_state(fd, state):
    if not state.get("iters"):  # 反復数が無い時は従来どおり iters の項目を書かない
        state = {k: v for k, v in state.items() if k != "iters"}
    data = (json.dumps(state, ensure_ascii=False) + "\n").encode("utf-8")
    try:
        os.ftruncate(fd, 0)
        os.lseek(fd, 0, os.SEEK_SET)
        if os.write(fd, data) != len(data):
            raise OSError(0, "書込みが途中で止まりました")
        os.fsync(fd)
    except OSError as exc:
        raise GpuQueueError(f"待ち行列の状態を書けません: {exc.strerror}")


# {"責務":{"_is_expired":"占有の記録が期限（RESIDUE_HOURS）を過ぎたかを返す"},
#  "引数":{"holder":"占有の記録（null なら期限切れではない）","now":"基準の時刻"},"戻り値":{"expired":"期限切れなら True"},"エラー":"なし"}
def _is_expired(holder, now):
    if holder is None:
        return False
    acquired = datetime.datetime.strptime(holder["acquired_at"], _TIME_FMT).replace(tzinfo=datetime.timezone.utc)
    return now - acquired >= datetime.timedelta(hours=RESIDUE_HOURS)


# {"責務":{"_sweep":"期限切れの占有の残骸を外す（状態の写しを変える。書き戻しは呼び出し側）"},
#  "引数":{"state":"状態の辞書","now":"基準の時刻"},"戻り値":{"state":"外した後の状態","changed":"外したら True"},"副作用":"なし（引数の辞書は変えない）"}
def _sweep(state, now):
    if _is_expired(state["holder"], now):
        return dict(state, holder=None), True
    return state, False


# {"責務":{"_holder_name":"占有者の利用者名を返す（占有が無ければ None）"},"引数":{"state":"状態の辞書"},"戻り値":{"user":"名前または None"},"エラー":"なし"}
def _holder_name(state):
    return None if state["holder"] is None else state["holder"]["user"]


# {"責務":{"sweep":"期限切れの占有の残骸を外して保存する（期限切れの掃除）"},
#  "引数":{"path":"状態ファイルのパス","now":"基準の時刻（省略時は今）"},"戻り値":{"expired":"残骸を外したら True"},
#  "副作用":{"ファイル":"残骸を外した時だけ状態ファイルを書き換える"},"エラー":{"GpuQueueError":"状態を読み書きできない・壊れている"}}
def sweep(path, now=None):
    fd = _open_locked(path, create=False)
    if fd is None:
        return {"expired": False}
    try:
        state, changed = _sweep(_read_state(fd), _now_utc(now))
        if changed:
            _write_state(fd, state)
        return {"expired": changed}
    finally:
        os.close(fd)


# {"責務":{"enqueue":"利用者を待ち行列の末尾へ加える（既に待っていれば加えない）。位置を返す"},
#  "処理":["名前と反復数を検査し、錠を取る","期限切れの残骸を外す","占有者なら位置 0、待ちにいなければ末尾へ加え、反復数があれば記録する","位置（1 始まり）を返す"],
#  "引数":{"path":"状態ファイルのパス","user":"利用者名","now":"基準の時刻（省略時は今）","iters":"学習の反復数（任意。無ければ None）"},
#  "戻り値":{"position":"待ちの位置（1 が次。占有者は 0）","holder":"占有者の利用者名（無ければ None）"},
#  "副作用":{"ファイル":"待ちに加えた時だけ状態ファイルを書く"},"エラー":{"GpuQueueError":"名前が不正・状態の読み書きの誤り"}}
def enqueue(path, user, now=None, iters=None):
    _check_user(user)
    iters = _check_iters(iters)
    fd = _open_locked(path, create=True)
    try:
        state, changed = _sweep(_read_state(fd), _now_utc(now))
        if _holder_name(state) == user:
            if changed:
                _write_state(fd, state)
            return {"position": 0, "holder": user}
        if user not in state["waiting"]:
            state = dict(state, waiting=state["waiting"] + [user],
                         iters=_set_iters(_iters_of(state), user, iters))
            changed = True
        if changed:
            _write_state(fd, state)
        return {"position": state["waiting"].index(user) + 1, "holder": _holder_name(state)}
    finally:
        os.close(fd)


# {"責務":{"try_acquire":"学習の開始の前に GPU の占有を試みる。取れたら占有者にし、取れなければ待ちに並べて順番を返す"},
#  "処理":["利用者が None（一般の人）なら、ファイルに触れずに取れた扱いで返す（待ち行列は使わない）","名前を検査し、錠を取る","期限切れの残骸を外す","占有が空いていて、待ちが無いか待ちの先頭が本人なら占有者にして取れた扱いにする","本人が既に占有者なら取れなかった扱いにする（同じ人の並行の要求）","それ以外は待ちに加え（無ければ）、位置を返す"],
#  "引数":{"path":"状態ファイルのパス","user":"利用者名（None は一般の人）","now":"基準の時刻（省略時は今）","iters":"学習の反復数（任意。待ちに加える時だけ記録する）"},
#  "戻り値":{"used":"待ち行列を使ったか","acquired":"占有できたか（一般の人は常に True）","position":"待ちの位置（取れた時と一般の人は 0）","holder":"占有者の利用者名（無ければ None）","reason":"取れなかった時の日本語の理由（取れた時は None）"},
#  "副作用":{"ファイル":"占有・待ちの変化があった時だけ状態ファイルを書く。一般の人は何も書かない"},
#  "エラー":{"GpuQueueError":"名前が不正・状態の読み書きの誤り（安全側で学習を始めない）"}}
def try_acquire(path, user, now=None, iters=None):
    if user is None:  # 一般の人（利用者なし）は待ち行列を使わない。今と同じく、そのまま進める
        return {"used": False, "acquired": True, "position": 0, "holder": None, "reason": None}
    _check_user(user)
    iters = _check_iters(iters)
    fd = _open_locked(path, create=True)
    try:
        state, changed = _sweep(_read_state(fd), _now_utc(now))
        holder = _holder_name(state)
        if holder is None and (not state["waiting"] or state["waiting"][0] == user):
            state = dict(state, holder={"user": user, "acquired_at": _now_utc(now).strftime(_TIME_FMT)},
                         waiting=[w for w in state["waiting"] if w != user],
                         iters=_set_iters(_iters_of(state), user, None))  # 占有に移ったので反復数の記録も外す
            _write_state(fd, state)
            return {"used": True, "acquired": True, "position": 0, "holder": user, "reason": None}
        if changed:
            _write_state(fd, state)
        if holder == user:
            return {"used": True, "acquired": False, "position": 0, "holder": user, "reason": "既に占有中です"}
        if user not in state["waiting"]:
            state = dict(state, waiting=state["waiting"] + [user],
                         iters=_set_iters(_iters_of(state), user, iters))
            _write_state(fd, state)
        position = state["waiting"].index(user) + 1
        return {"used": True, "acquired": False, "position": position, "holder": holder,
                "reason": f"順番待ち（位置 {position}）です"}
    finally:
        os.close(fd)


# {"責務":{"release":"占有者が学習の終了時に占有を解放する（占有者本人の時だけ）"},
#  "処理":["一般の人（None）と状態ファイルが無い時は何もしない","錠を取り、占有者が本人なら占有を空にして保存する"],
#  "引数":{"path":"状態ファイルのパス","user":"利用者名（None は一般の人）","now":"基準の時刻（省略時は今）"},
#  "戻り値":{"released":"占有を解放したら True"},"副作用":{"ファイル":"解放した時だけ状態ファイルを書く"},
#  "エラー":{"GpuQueueError":"名前が不正・状態の読み書きの誤り"}}
def release(path, user, now=None):
    if user is None:
        return {"released": False}
    _check_user(user)
    fd = _open_locked(path, create=False)
    if fd is None:
        return {"released": False}
    try:
        state = _read_state(fd)
        if _holder_name(state) != user:
            return {"released": False}
        _write_state(fd, dict(state, holder=None))
        return {"released": True}
    finally:
        os.close(fd)


# {"責務":{"_status_state":"錠の中で状態を読み、期限切れの占有を無いものとして返す（書き換えない）"},
#  "引数":{"path":"状態ファイルのパス","now":"基準の時刻（省略時は今）"},
#  "戻り値":{"state":"期限切れを外した写しの状態の辞書（holder・waiting・iters を持つ）"},
#  "副作用":{"ファイル":"読むだけ（作らない）"},"エラー":{"GpuQueueError":"状態が壊れている・読めない"}}
def _status_state(path, now=None):
    fd = _open_locked(path, create=False)
    try:
        state = _read_state(fd)
    finally:
        if fd is not None:
            os.close(fd)
    state, _ = _sweep(state, _now_utc(now))
    return state


# {"責務":{"status":"待ち行列の状態を返す（占有者の名前と待ちの位置だけ。token は含めない）。読むだけ"},
#  "処理":["ファイルが無ければ空の状態とする","錠の中で読み、期限切れの占有は無いものとして返す（書き換えない）","待ちの一覧を 1 始まりの位置つきで返す"],
#  "引数":{"path":"状態ファイルのパス","now":"基準の時刻（省略時は今）"},
#  "戻り値":{"holder":"占有者の利用者名（無ければ None）","acquired_at":"占有の時刻（無ければ None）","expires_at":"残骸の期限の時刻（無ければ None）","waiting":"[{position, user}] の一覧","waiting_count":"待ちの人数"},
#  "副作用":{"ファイル":"読むだけ（作らない）"},"エラー":{"GpuQueueError":"状態が壊れている・読めない"}}
def status(path, now=None):
    state = _status_state(path, now=now)
    holder = state["holder"]
    acquired_at = holder["acquired_at"] if holder else None
    expires_at = None
    if acquired_at:
        start = datetime.datetime.strptime(acquired_at, _TIME_FMT).replace(tzinfo=datetime.timezone.utc)
        expires_at = (start + datetime.timedelta(hours=RESIDUE_HOURS)).strftime(_TIME_FMT)
    waiting = [{"position": i + 1, "user": u} for i, u in enumerate(state["waiting"])]
    return {"holder": _holder_name(state), "acquired_at": acquired_at, "expires_at": expires_at,
            "waiting": waiting, "waiting_count": len(waiting)}


UNKNOWN_WAIT = "不明"  # 見積もり待ち時間が無い時の表示（推定の値が無いことを示す）


# {"責務":{"_format_estimate":"見積もり待ち時間の表示文字列を作る。値が無ければ「不明」、あれば推定と明記した分数を返す"},
#  "引数":{"seconds":"見積もりの秒数（無ければ None）"},"戻り値":{"label":"表示文字列（無い時は「不明」、ある時は「約N分（推定）」）"},
#  "エラー":"なし"}
def _format_estimate(seconds):
    if seconds is None:
        return UNKNOWN_WAIT
    minutes = max(1, round(seconds / 60))  # 1 分未満も 1 分として表す（0 分と誤解させない）
    return f"約{minutes}分（推定）"


# {"責務":{"_estimate_units":"待ち全員の作業量（反復数の合計）を求める。反復数の無い人は粗い目安として 1 反復扱いにする"},
#  "引数":{"state":"状態の辞書（waiting と iters を持つ）"},
#  "戻り値":{"units":"反復数の合計（反復数が無い人は 1 として足す）","coarse":"粗い目安（反復数の無い人がいた）なら True"},
#  "副作用":"なし","エラー":"なし"}
def _estimate_units(state):
    table = _iters_of(state)
    units = 0
    coarse = False
    for user in state["waiting"]:
        if user in table:
            units += table[user]
        else:
            units += 1  # 反復数の無い人は件数として 1 反復扱い（従来の粗い目安）
            coarse = True
    return {"units": units, "coarse": coarse}


# {"責務":{"waiting_list_view":"待ち行列の順番（登録順）と、各学習の識別子・見積もり待ち時間の一覧を返す。読むだけ"},
#  "処理":["_status_state で待ちの一覧と反復数を読む（期限切れの書き換えはしない）","待ちの合計の作業量（反復数の合計。無い人は 1 反復）を求める","1 反復の秒数が無ければ「不明」、あれば待ち時間の推定（作業量 × 1 反復の秒数）を表示する","反復数が無い人がいた時は粗い目安として注記を付ける"],
#  "引数":{"path":"状態ファイルのパス（無ければ待ちは無いものとして扱う）","now":"基準の時刻（省略時は今）","seconds_per_iter":"直近の 1 反復あたりの秒数（無ければ None。wait_estimate の速度から渡す）"},
#  "戻り値":{"rows":"[{position, identifier, estimated_wait, note}] の一覧。待ちが無ければ空の一覧。estimated_wait は「不明」または「約N分（推定）」。note は粗い目安の時だけ ESTIMATE_NOTE、それ以外は None"},
#  "副作用":{"ファイル":"読むだけ（作らない・書き換えない）"},
#  "エラー":{"GpuQueueError":"状態が壊れている・読めない（status と同じ）","ValueError":"seconds_per_iter が正の有限の数でない時（wait_estimate と同じ）"}}
def waiting_list_view(path, now=None, seconds_per_iter=None):
    state = _status_state(path, now=now)
    if not state["waiting"]:
        return []
    est = _estimate_units(state)
    # 見積もりは待ち全員の反復数の合計 × 1 反復の秒数（wait_estimate の件数の引数に合計を渡す）
    seconds = wait_estimate.estimate_wait_seconds(seconds_per_iter, est["units"])
    note = wait_estimate.ESTIMATE_NOTE if est["coarse"] and seconds is not None else None
    return [{"position": i + 1, "identifier": user,
             "estimated_wait": _format_estimate(seconds), "note": note}
            for i, user in enumerate(state["waiting"])]
