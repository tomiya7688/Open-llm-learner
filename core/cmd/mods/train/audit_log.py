# 誰がいつ何を学習・配信したかの、追記のみの監査記録（U544）。
# {"責務":{"module":"JSON 行（JSONL）を 1 件ずつ末尾へ追記する。既存の行は書き換えない"},
#  "処理":["時刻（UTC）・利用者の名前・操作・結果の 4 項目だけを 1 行に書く","O_APPEND で開き、1 回の write と fsync で書く","書けない時は例外を送出する（黙って捨てない）"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"指定の記録ファイルの末尾へ追記する"},
#  "エラー":"書込みの失敗は AuditError",
#  "補足":["絶対パス・トークンの値・本文は書かない。操作は /ops/<名前> や /package のような経路名だけ","同一プロセス内は錠で直列にする"]}
import datetime
import fcntl
import hashlib
import json
import os
import re
import threading

RESULTS = ("開始", "成功", "失敗", "期限切れ")  # 結果の値。開始は実行前の受理の記録、期限切れは期限を過ぎたトークンの拒否（U560）
GENESIS = "0" * 64  # 最初の行の prev（直前の行が無い印）
_HASH_RE = re.compile(r"^[0-9a-f]{64}$")  # prev の形（SHA-256 の 16 進）
_OP_RE = re.compile(r"^/[A-Za-z0-9_./-]{0,63}$")  # 操作名の形。@ や空白を許さず、メールアドレス・氏名・トークンの値を入れにくくする（U701）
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
    #  "処理":["項目を検査する","錠の中で直前の行のハッシュ（prev。最初は GENESIS）を求め、時刻（UTC・秒）を付けた 1 行の JSON を作る（U701）","O_APPEND で一度に書き fsync する"],
    #  "引数":{"user":"利用者の名前","op":"操作の経路名（/ops/train など）","result":"開始・成功・失敗"},"戻り値":{"record":"書いた辞書"},
    #  "副作用":{"ファイル":"1 行追記する"},"エラー":{"AuditError":"項目が不正、または書けない（呼び出し側は操作を失敗させる）"}}
    def append(self, user, op, result):
        if result not in RESULTS:
            raise AuditError("結果は 開始・成功・失敗・期限切れ のどれかにしてください")
        if not isinstance(user, str) or not (user == "-" or _NAME_RE.match(user)):
            raise AuditError("利用者名の形が不正です")
        if not isinstance(op, str) or not _OP_RE.match(op):
            raise AuditError("操作名の形が不正です")
        ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with self._lock:
            try:
                fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX)  # 別プロセス（学習と配信）との順序も守る。prev の読取りと追記を一続きにする
                    record = {"time": ts, "user": user, "op": op, "result": result, "prev": _last_hash(self.path)}
                    line = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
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


# {"責務":{"_line_hash":"1 行の生のバイト列（改行を除く）の SHA-256 を 16 進で返す（U701）"},"引数":{"raw":"行のバイト列"},"戻り値":{"digest":"ハッシュ"},"エラー":"なし"}
def _line_hash(raw):
    return hashlib.sha256(raw.rstrip(b"\r\n")).hexdigest()


# {"責務":{"_last_hash":"記録ファイルの最後の行のハッシュを返す。空なら GENESIS（U701）"},
#  "処理":["末尾から読み、最後の空でない行を探す","行が見つかるまで読む範囲を広げる"],"引数":{"path":"記録ファイルのパス"},
#  "戻り値":{"digest":"最後の行のハッシュ"},"副作用":{"ファイル":"読むだけ"},"エラー":"読めなければ OSError"}
def _last_hash(path):
    size = os.path.getsize(path)
    span = 4096
    while True:
        with open(path, "rb") as f:
            f.seek(max(0, size - span))
            tail = f.read().rstrip(b"\r\n")
        if not tail:
            return GENESIS
        if b"\n" in tail or span >= size:
            return _line_hash(tail.rpartition(b"\n")[2])
        span *= 4


# {"責務":{"verify_chain":"記録ファイルの prev の連鎖を先頭から検査し、途中の行の変更・削除・挿入を見つける（U701）"},
#  "処理":["prev の無い古い形式の行は、連鎖の付いた行より前にある時だけ許す","連鎖の付いた最初の行は、直前の行のハッシュ（先頭なら GENESIS）と一致するかを見る","以降の行は、直前の行の生のバイト列のハッシュと prev が一致するかを見る","JSON でない行・項目が不正な行も不整合として報告する"],
#  "引数":{"path":"記録ファイルのパス"},"戻り値":{"result":"{ok: 真偽, count: 行数, bad_line: 最初の不整合の行番号（1 始まり。無ければ None）, reason: 理由}"},
#  "副作用":{"ファイル":"読むだけ"},"エラー":{"AuditError":"存在するのに読めない"},
#  "補足":["末尾の行を丸ごと削る（切り詰め）は連鎖だけでは見えない。最後の行のハッシュを別に控えて比べる","無いファイルは空の記録として ok"]}
def verify_chain(path):
    prev_hash = GENESIS
    chained = False
    count = 0
    try:
        with open(path, "rb") as f:
            for raw in f:
                if not raw.strip():
                    continue
                count += 1
                try:
                    rec = json.loads(raw.decode("utf-8"))
                except (ValueError, UnicodeDecodeError):
                    return {"ok": False, "count": count, "bad_line": count, "reason": "JSON として読めない行があります"}
                if not _valid_record(rec):
                    return {"ok": False, "count": count, "bad_line": count, "reason": "項目が不正な行があります"}
                if "prev" in rec:
                    if (not chained and count > 1 and prev_hash != rec["prev"]) or (chained and prev_hash != rec["prev"]) \
                            or (not chained and count == 1 and rec["prev"] != GENESIS):
                        return {"ok": False, "count": count, "bad_line": count, "reason": "prev が直前の行と一致しません（改ざん・削除の疑い）"}
                    chained = True
                elif chained:
                    return {"ok": False, "count": count, "bad_line": count, "reason": "連鎖の途中に prev の無い行があります"}
                prev_hash = _line_hash(raw)
    except FileNotFoundError:
        return {"ok": True, "count": 0, "bad_line": None, "reason": "記録がありません"}
    except OSError as exc:
        raise AuditError(f"監査記録を読めません: {exc.strerror}")
    return {"ok": True, "count": count, "bad_line": None, "reason": "連鎖は正しいです"}


SEARCH_LIMIT_MAX = 1000  # 1 回の検索で返す件数の上限
SEARCH_LIMIT_DEFAULT = 100  # 件数の指定が無い時の既定
_TIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")  # 記録の時刻の形（秒まで・UTC）


# {"責務":{"_valid_record":"読み出した 1 行が、記録の 4 項目をすべて正しい形で持つかを調べる（U559）"},
#  "処理":["辞書で、time・user・op・result がすべて文字列であることを確かめる","time の形・result の値・user の形を検査する"],
#  "引数":{"rec":"JSON として読んだ値"},"戻り値":{"ok":"正しければ True（余分な項目は許さず、4 項目だけの辞書）"},"エラー":"なし"}
def _valid_record(rec):
    base = {"time", "user", "op", "result"}
    if not isinstance(rec, dict) or set(rec) not in (base, base | {"prev"}):  # prev は U701 以降の行だけが持つ
        return False
    if "prev" in rec and not (isinstance(rec["prev"], str) and _HASH_RE.match(rec["prev"])):
        return False
    if not all(isinstance(v, str) for v in rec.values()):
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


TRAIN_AUDIT_ENV = "OLL_SERVE_AUDIT_LOG"  # 学習の入口も配信と同じ記録ファイルへ書く（無ければ記録しない）
USER_ENV = "OLL_AUDIT_USER"  # 学習の操作をした利用者名（無い・不正なら "-"）
AUDITED_OPS = ("train", "regrowth", "finetune", "distill")  # 記録する学習系の op


# {"責務":{"begin_op":"学習系の op の入口で 開始 を記録し、終了時に 成功／失敗 を記録する関数を返す（U701）"},
#  "処理":["op が対象でない・記録ファイルの指定が無ければ何もしない関数を返す","利用者名は環境変数 OLL_AUDIT_USER（形が不正なら -）","開始を追記し、書けなければ AuditError（学習は始めない）"],
#  "引数":{"op":"op の名前（train など）","environ":"環境変数の辞書（省略時は os.environ）"},
#  "戻り値":{"finish":"finish(ok) を呼ぶと 成功／失敗 を 1 行追記する関数（追記失敗は標準エラーへ出すだけ）"},
#  "副作用":{"ファイル":"記録ファイルへ追記する"},"エラー":{"AuditError":"開始を書けない"},
#  "補足":["要求の本文・パス・トークンは記録しない。書くのは /ops/<op> だけ"]}
def begin_op(op, environ=None):
    env = os.environ if environ is None else environ
    path = env.get(TRAIN_AUDIT_ENV)
    if op not in AUDITED_OPS or not path:
        return lambda ok: None
    user = env.get(USER_ENV, "-")
    if not isinstance(user, str) or not _NAME_RE.match(user):
        user = "-"
    log = AuditLog(path)
    name = "/ops/" + op
    log.append(user, name, "開始")

    def finish(ok):
        try:
            log.append(user, name, "成功" if ok else "失敗")
        except AuditError as exc:
            import sys
            print(f"監査記録の追記に失敗しました: {exc}", file=sys.stderr, flush=True)

    return finish
