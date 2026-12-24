"""実行中の学習の停止要求を、学習の種類によらず同じ仕組みで扱う共通の部品（N306）。

学習は run_registered で out_dir を登録し、ループの各ステップで stop_requested を見る。
登録簿 ACTIVE_RUNS と錠 STOP_LOCK は trainer.py と共有する（停止の宛先を一つにするため）。
"""
import json
import os
import threading
from contextlib import contextmanager

STOP_LOCK = threading.Lock()  # 停止要求の登録簿を守る錠（trainer.py と共有する）
ACTIVE_RUNS = {}  # 実行中の学習の out_dir（絶対パス）→ 停止の印（threading.Event）（trainer.py と共有する）
_LOCAL = threading.local()  # いま実行中の学習の停止の印（スレッドごとに持つ）


# {"責務":{"run_key":"out_dir から停止要求の宛先（絶対パス）を作る"},
#  "処理":["out_dir が空でない文字列なら絶対パスにして返す","それ以外は None を返す"],
#  "引数":{"out_dir":"学習の out_dir"},
#  "戻り値":{"宛先":"絶対パス、または None"}}
def run_key(out_dir):
    if not isinstance(out_dir, str) or not out_dir:
        return None
    return os.path.abspath(out_dir)


# {"責務":{"run_registered":"学習の間だけ out_dir を実行中として登録し、停止の印を学習のループへ渡す"},
#  "処理":["out_dir から宛先を作り、無ければ登録せず印だけ作る（停止は効かない）","同じ宛先が既に実行中なら ValueError にする","登録し、このスレッドの印として置く","学習の終わり（失敗でも）に登録と印を外す"],
#  "引数":{"out_dir":"登録する学習の out_dir"},
#  "戻り値":{"印":"threading.Event。学習のループは stop_requested で見る"},
#  "副作用":{"メモリ":"ACTIVE_RUNS に登録し、終わりに外す"},
#  "エラー":{"ValueError":"同じ out_dir の学習が実行中の時"},
#  "補足":"with 文で使う。trainer.train と同じ登録簿を使うので、POST /ops/stop（trainer.request_stop）から止められる"}
@contextmanager
def run_registered(out_dir):
    key = run_key(out_dir)
    ev = threading.Event()
    if key is not None:
        with STOP_LOCK:
            if key in ACTIVE_RUNS:
                raise ValueError("同じ out_dir の学習が実行中です")
            ACTIVE_RUNS[key] = ev
    prev = getattr(_LOCAL, "ev", None)
    _LOCAL.ev = ev
    try:
        yield ev
    finally:
        _LOCAL.ev = prev
        if key is not None:
            with STOP_LOCK:
                ACTIVE_RUNS.pop(key, None)


# {"責務":{"stop_requested":"いま実行中の学習に停止要求が来ているかを返す（ループの各ステップで呼ぶ）"},
#  "処理":["このスレッドの印が無ければ偽を返す","印が立っていれば真を返す"],
#  "引数":{},
#  "戻り値":{"停止":"停止要求が来ていれば真"},
#  "補足":"印は読むだけで変えない。止めるかどうかと後始末は呼び出し側が決める"}
def stop_requested():
    ev = getattr(_LOCAL, "ev", None)
    return ev is not None and ev.is_set()


# {"責務":{"emit_stopped":"停止で終わったことを EVENT の行として標準出力へ出す（trainer.emit と同じ書式）"},
#  "処理":["{name: stopped, data: 中身} を JSON の一行にする","標準出力へ EVENT: の接頭辞で書き、すぐ流す"],
#  "引数":{"data":"停止の中身（step・steps など。JSON にできる値）"},
#  "戻り値":{"型":"なし"},
#  "副作用":{"標準出力":"EVENT: の一行を出す"}}
def emit_stopped(data):
    print("EVENT: " + json.dumps({"name": "stopped", "data": data}, ensure_ascii=False), flush=True)
