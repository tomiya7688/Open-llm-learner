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

RESULTS = ("開始", "成功", "失敗", "期限切れ")  # 結果の値。開始は実行前の受理の記録、期限切れは期限を過ぎたトークンの拒否（U560）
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
            raise AuditError("結果は 開始・成功・失敗・期限切れ のどれかにしてください")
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

    # {"責務":{"search":"この記録ファイルを search_records で検索する（U559）"},"引数":{"**conditions":"search_records と同じ条件"},"戻り値":{"records":"条件に合う辞書のリスト"},"エラー":{"AuditError":"条件の不正・読めない"}}
    def search(self, **conditions):
        return search_records(self.path, **conditions)


SEARCH_LIMIT_MAX = 1000  # 1 回の検索で返す件数の上限
SEARCH_LIMIT_DEFAULT = 100  # 件数の指定が無い時の既定
_TIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")  # 記録の時刻の形（秒まで・UTC）


# {"責務":{"_valid_record":"読み出した 1 行が、記録の 4 項目をすべて正しい形で持つかを調べる（U559）"},
#  "処理":["辞書で、time・user・op・result がすべて文字列であることを確かめる","time の形・result の値・user の形を検査する"],
#  "引数":{"rec":"JSON として読んだ値"},"戻り値":{"ok":"正しければ True（余分な項目は許さず、4 項目だけの辞書）"},"エラー":"なし"}
def _valid_record(rec):
    if not isinstance(rec, dict) or set(rec) != {"time", "user", "op", "result"}:
        return False
    if not all(isinstance(rec[k], str) for k in rec):
        return False
    return bool(_TIME_RE.match(rec["time"])) and rec["result"] in RESULTS and (rec["user"] == "-" or bool(_NAME_RE.match(rec["user"])))


# {"責務":{"read_records":"監査記録ファイルを先頭から読み、正しい行だけを辞書の並びで返す（U559）"},
#  "処理":["UTF-8 として 1 行ずつ読む","空行・JSON でない行・項目の足りない／不正な行は読み飛ばす（壊れた行があっても読み続ける）"],
#  "引数":{"path":"記録ファイルのパス"},"戻り値":{"records":"記録順の辞書のリスト（無いファイルは空）"},
#  "副作用":{"ファイル":"読むだけで書き換えない"},"エラー":{"AuditError":"存在するのに読めない"},
#  "補足":["途中で切れた末尾の行（書込み中）も読み飛ばす"]}
def read_records(path):
    records = []
    try:
        with open(path, "rb") as f:
            for raw in f:
                try:
                    rec = json.loads(raw.decode("utf-8"))
                except (ValueError, UnicodeDecodeError):
                    continue
                if _valid_record(rec):
                    records.append(rec)
    except FileNotFoundError:
        return []
    except OSError as exc:
        raise AuditError(f"監査記録を読めません: {exc.strerror}")
    return records


# {"責務":{"search_records":"記録を利用者・操作・結果・期間で絞り込み、新しい行を最大 limit 件返す（U559）"},
#  "処理":["指定された条件だけを AND で適用する（None は絞らない）","期間は since 以上・until 以下（どちらも含む。秒まで・UTC の同じ形）","条件の形と limit を検査する","絞った結果の末尾（新しい側）から limit 件を、記録順のまま返す"],
#  "引数":{"path":"記録ファイルのパス","user":"利用者名","op":"操作名（完全一致）","result":"結果の値","since":"開始時刻 YYYY-MM-DDTHH:MM:SSZ","until":"終了時刻（同形式）","limit":"件数（1〜1000。既定 100）"},
#  "戻り値":{"records":"条件に合う辞書のリスト"},"副作用":{"ファイル":"読むだけ"},
#  "エラー":{"AuditError":"条件の形が不正（since > until を含む）、または読めない"}}
def search_records(path, user=None, op=None, result=None, since=None, until=None, limit=SEARCH_LIMIT_DEFAULT):
    if result is not None and result not in RESULTS:
        raise AuditError("結果の条件は 開始・成功・失敗・期限切れ のどれかにしてください")
    for label, value in (("user", user), ("op", op)):
        if value is not None and not isinstance(value, str):
            raise AuditError(f"{label} の条件は文字列にしてください")
    for label, value in (("since", since), ("until", until)):
        if value is not None and not (isinstance(value, str) and _TIME_RE.match(value)):
            raise AuditError(f"{label} は YYYY-MM-DDTHH:MM:SSZ の形にしてください")
    if since is not None and until is not None and since > until:
        raise AuditError("since は until 以前にしてください")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= SEARCH_LIMIT_MAX:
        raise AuditError(f"limit は 1 以上 {SEARCH_LIMIT_MAX} 以下の整数にしてください")
    hits = [r for r in read_records(path)
            if (user is None or r["user"] == user) and (op is None or r["op"] == op) and (result is None or r["result"] == result)
            and (since is None or r["time"] >= since) and (until is None or r["time"] <= until)]
    return hits[-limit:]
