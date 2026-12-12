# 誰がいつ何を学習・配信したかの、追記のみの監査記録（U544）。
# {"責務":{"module":"JSON 行（JSONL）を 1 件ずつ末尾へ追記する。既存の行は書き換えない"},
#  "処理":["時刻（UTC）・利用者の名前・操作・結果の 4 項目だけを 1 行に書く","O_APPEND で開き、1 回の write と fsync で書く","書けない時は例外を送出する（黙って捨てない）"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"指定の記録ファイルの末尾へ追記する"},
#  "エラー":"書込みの失敗は AuditError",
#  "補足":["絶対パス・トークンの値・本文は書かない。操作は /ops/<名前> や /package のような経路名だけ","同一プロセス内は錠で直列にする"]}
import datetime
import json
import os
import re
import threading

RESULTS = ("開始", "成功", "失敗")  # 結果の値。開始は実行前の受理の記録
_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,32}$")  # 利用者名の形（tokens.NAME_RE と同じ。不明な利用者は "-"）


# {"責務":{"AuditError":"監査記録の書込み・項目の誤りを表す例外"}}
class AuditError(Exception):
    pass


# {"責務":{"AuditLog":"追記のみの監査記録ファイルへの書き手"},
#  "フィールド":{"path":"記録ファイルのパス（記録には書かない）","_lock":"同一プロセスでの直列化の錠"}}
class AuditLog:
    # {"責務":{"__init__":"記録ファイルを決め、開けるかをすぐ確かめる"},"引数":{"path":"記録ファイルのパス"},
    #  "副作用":{"ファイル":"無ければ空のファイルを作る（既存の内容は変えない）"},"エラー":{"AuditError":"開けない"}}
    def __init__(self, path):
        self.path = path
        self._lock = threading.Lock()
        try:
            os.close(os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600))
        except OSError as exc:
            raise AuditError(f"監査記録を開けません: {exc.strerror}")

    # {"責務":{"append":"監査の 1 件を末尾へ追記する"},
    #  "処理":["項目を検査する","時刻（UTC・秒）を付けた 1 行の JSON を作る","O_APPEND で一度に書き fsync する"],
    #  "引数":{"user":"利用者の名前","op":"操作の経路名（/ops/train など）","result":"開始・成功・失敗"},"戻り値":{"record":"書いた辞書"},
    #  "副作用":{"ファイル":"1 行追記する"},"エラー":{"AuditError":"項目が不正、または書けない（呼び出し側は操作を失敗させる）"}}
    def append(self, user, op, result):
        if result not in RESULTS:
            raise AuditError("結果は 開始・成功・失敗 のどれかにしてください")
        if not isinstance(user, str) or not (user == "-" or _NAME_RE.match(user)):
            raise AuditError("利用者名の形が不正です")
        if not isinstance(op, str) or not op.startswith("/") or len(op) > 64 or any(c in op for c in "\r\n\0"):
            raise AuditError("操作名の形が不正です")
        ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        record = {"time": ts, "user": user, "op": op, "result": result}
        line = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
        with self._lock:
            try:
                fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
                try:
                    if os.write(fd, line) != len(line):
                        raise OSError(0, "書込みが途中で止まりました")
                    os.fsync(fd)
                finally:
                    os.close(fd)
            except OSError as exc:
                raise AuditError(f"監査記録を書けません: {exc.strerror}")
        return record
