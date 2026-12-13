# 利用者ごとの配信トークンを、ハッシュだけでファイルに持つ部品（U700）。
# {"責務":{"module":"トークンの値を平文で保存せず、SHA-256 のハッシュと利用者名・発行・失効の状態だけをファイルに持つ"},
#  "処理":["issue で新しいトークンを作り、ハッシュだけを保存して値は呼び出し側へ一度だけ返す","revoke で状態を失効にする","identify は Authorization の Bearer のハッシュが有効な利用者に一致した時だけ名前を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"保存先の JSON を原子的に書き換える（権限 0600）"},
#  "エラー":"保存先・名前の誤りは ValueError",
#  "補足":["保存先の形は {\"version\":1,\"users\":{名前:{sha256,status,issued,revoked}}}","既存の OLL_SERVE_TOKEN・OLL_SERVE_TOKENS は tokens.py のまま動く。これは追加の認証元","照合はハッシュを定数時間で比べ、全件を打ち切らず比べる"]}
import datetime
import hashlib
import hmac
import json
import os
import secrets

import atomic_io
import audit_log
import tokens

STORE_ENV = "OLL_SERVE_TOKEN_STORE"  # ハッシュの保存先ファイルのパス
ACTIVE = "active"  # 有効
REVOKED = "revoked"  # 失効
ROLE_ADMIN = "admin"  # 全件の監査検索ができる（U832）
ROLE_USER = "user"  # 自分の利用者名の記録だけ検索できる。role の無い既存のトークンもこれ（U832）
ROLES = (ROLE_ADMIN, ROLE_USER)  # 利用者の role の値


# {"責務":{"_now":"UTC の今を秒までの文字列にする"},"引数":{},"戻り値":{"time":"YYYY-MM-DDTHH:MM:SSZ"},"エラー":"なし"}
def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# {"責務":{"hash_token":"トークンの値の SHA-256（16 進 64 文字）を返す"},"引数":{"token":"トークンの値"},"戻り値":{"digest":"ハッシュ"},"エラー":"なし"}
def hash_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


# {"責務":{"load":"保存先を読み、利用者の表を返す"},
#  "処理":["無いファイルは空の表","JSON・形・状態・ハッシュの形を検査する"],
#  "引数":{"path":"保存先のパス"},"戻り値":{"users":"名前から {sha256,status,issued,revoked} への辞書"},
#  "副作用":{"ファイル":"読むだけ"},"エラー":{"ValueError":"読めない・形が不正（トークンの値は含めない）"}}
def load(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            doc = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        raise ValueError(f"トークンの保存先を読めません: {type(exc).__name__}")
    users = doc.get("users") if isinstance(doc, dict) else None
    if not isinstance(doc, dict) or doc.get("version") != 1 or not isinstance(users, dict):
        raise ValueError("トークンの保存先の形が不正です")
    for name, rec in users.items():
        digest = rec.get("sha256") if isinstance(rec, dict) else None
        if not tokens.NAME_RE.match(name) or rec.get("status") not in (ACTIVE, REVOKED) \
                or not (isinstance(digest, str) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest)) \
                or ("role" in rec and rec["role"] not in ROLES):  # role は無い既存の項目もある（U832）
            raise ValueError("トークンの保存先の項目が不正です")
    return users


# {"責務":{"_save":"利用者の表を保存先へ原子的に書く（権限 0600）"},"引数":{"path":"保存先","users":"利用者の表"},"戻り値":"なし","副作用":{"ファイル":"置き換える"},"エラー":"書けなければ OSError"}
def _save(path, users):
    atomic_io.atomic_write_json(path, {"version": 1, "users": users}, indent=1, sort_keys=True)
    os.chmod(path, 0o600)


# {"責務":{"issue":"利用者にトークンを発行し、ハッシュだけを保存する"},
#  "処理":["名前の形を検査する","有効な同名の利用者がいれば拒否する（失効済みなら再発行できる）","32 バイトの乱数からトークンを作りハッシュを保存する"],
#  "引数":{"path":"保存先","name":"利用者名","token":"指定する値（省略時は乱数。16 文字以上）","role":"admin か user（省略時は user。U832）"},
#  "戻り値":{"token":"発行したトークンの値（保存されないので、ここで一度だけ渡す）"},"副作用":{"ファイル":"保存先を更新する"},
#  "エラー":{"ValueError":"名前が不正・有効な同名がある・値が短い・他の利用者と同じ値・role が不正"}}
def issue(path, name, token=None, role=ROLE_USER):
    if not isinstance(name, str) or not tokens.NAME_RE.match(name):
        raise ValueError("利用者名は英数字・_・.・- の 1〜32 文字にしてください")
    if role not in ROLES:
        raise ValueError("role は admin か user にしてください")
    users = load(path)
    if name in users and users[name]["status"] == ACTIVE:
        raise ValueError(f"利用者 {name} は有効なトークンを持っています。先に失効してください")
    token = token if token is not None else secrets.token_urlsafe(32)
    if len(token) < tokens.MIN_TOKEN:
        raise ValueError(f"トークンは {tokens.MIN_TOKEN} 文字以上にしてください")
    digest = hash_token(token)
    if any(rec["sha256"] == digest for rec in users.values()):
        raise ValueError("そのトークンは他の利用者と同じです")
    users[name] = {"sha256": digest, "status": ACTIVE, "issued": _now(), "revoked": None, "role": role}
    _save(path, users)
    return token


# {"責務":{"revoke":"利用者のトークンを失効にする"},"引数":{"path":"保存先","name":"利用者名"},"戻り値":"なし",
#  "副作用":{"ファイル":"状態と失効時刻を書く"},"エラー":{"ValueError":"未登録の利用者"},"補足":["失効済みへの再実行は時刻を変えない"]}
def revoke(path, name):
    users = load(path)
    if name not in users:
        raise ValueError(f"利用者 {name} は登録されていません")
    if users[name]["status"] == ACTIVE:
        users[name]["status"] = REVOKED
        users[name]["revoked"] = _now()
        _save(path, users)


# {"責務":{"list_tokens":"利用者ごとのトークンの識別子・発行日・失効の有無を一覧にする（値は返さない）（U1305）"},
#  "処理":["保存先を load で読み、名前の順に並べる","ハッシュは返さず、名前・role・状態・発行日・失効の有無と失効時刻だけを作る"],
#  "引数":{"path":"保存先のパス"},
#  "戻り値":{"rows":"名前・role・status・issued・revoked（失効時刻。無ければ None）・is_revoked（真偽）の辞書のリスト"},
#  "副作用":{"ファイル":"読むだけ"},"エラー":{"ValueError":"保存先が読めない・形が不正（load と同じ）"},
#  "補足":["トークンの値もハッシュも返さない。識別子は利用者名（利用者ごとに有効なトークンは 1 つ）"]}
def list_tokens(path):
    users = load(path)
    rows = []
    for name in sorted(users):
        rec = users[name]
        rows.append({
            "name": name,
            "role": rec.get("role", ROLE_USER),
            "status": rec["status"],
            "issued": rec.get("issued"),
            "revoked": rec.get("revoked"),
            "is_revoked": rec["status"] == REVOKED,
        })
    return rows


# {"責務":{"revoke_audited":"利用者のトークンを失効にし、その事実を監査記録へ 1 行追記する（U1305）"},
#  "処理":["未登録の名前は 失敗 を記録してから ValueError にする（名前の形が不正なら記録せず ValueError）",
#          "revoke で状態を失効にし、成功を記録する","監査記録の書込みに失敗したら AuditError を送出する（失効は済んでいる）"],
#  "引数":{"path":"保存先","name":"失効させる利用者名（識別子）","log":"audit_log.AuditLog の記録先",
#          "actor":"操作した管理者の利用者名（無ければ -）"},
#  "戻り値":{"record":"書いた監査記録の辞書（失敗時は送出する）"},
#  "副作用":{"ファイル":"保存先の状態を失効にし、監査記録へ 1 行追記する"},
#  "エラー":{"ValueError":"未登録の利用者・名前の形が不正","AuditError":"監査記録を書けない"},
#  "補足":["監査の op は /tokens/revoke/<利用者名>、user は操作者。トークンの値は記録しない"]}
def revoke_audited(path, name, log, actor="-"):
    if not isinstance(name, str) or not tokens.NAME_RE.match(name):
        raise ValueError("利用者名の形が不正です")
    # 操作者の形を失効の前に確かめる。記録だけ失敗して失効が済む状態を作らないため
    if not isinstance(actor, str) or not (actor == "-" or tokens.NAME_RE.match(actor)):
        raise ValueError("操作者の名前の形が不正です")
    op = "/tokens/revoke/" + name
    if name not in load(path):
        log.append(actor, op, "失敗")
        raise ValueError(f"利用者 {name} は登録されていません")
    revoke(path, name)
    return log.append(actor, op, "成功")


# {"責務":{"identify_user":"Bearer トークンのハッシュが有効な利用者に一致した時だけ、その名前と role を返す（U832）"},
#  "処理":["Bearer で始まらなければ None","全利用者とハッシュを定数時間で比べ、一致した行が有効な時だけ名前と role を返す（失効・未登録は None）","role の無い行は user とみなす"],
#  "引数":{"header":"Authorization ヘッダの値","path":"保存先（読めない・不正なら None＝拒否）"},"戻り値":{"result":"(名前, role) の組。通さない時は None"},
#  "副作用":{"ファイル":"読むだけ（毎回読むので、失効は直ちに効く）"},"エラー":"読めない時は例外にせず None（安全側）"}
def identify_user(header, path):
    if not isinstance(header, str) or not header.startswith("Bearer "):
        return None
    try:
        users = load(path)
    except ValueError:
        return None
    given = hash_token(header[7:]).encode("ascii")
    found = None
    for name, rec in users.items():
        if hmac.compare_digest(given, rec["sha256"].encode("ascii")) and rec["status"] == ACTIVE:
            found = (name, rec.get("role", ROLE_USER))
    return found


# {"責務":{"identify":"Bearer トークンのハッシュが有効な利用者に一致した時だけ、その名前を返す"},
#  "処理":["identify_user の名前だけを返す"],
#  "引数":{"header":"Authorization ヘッダの値","path":"保存先（読めない・不正なら None＝拒否）"},"戻り値":{"name":"利用者名。通さない時は None"},
#  "副作用":{"ファイル":"読むだけ"},"エラー":"読めない時は例外にせず None（安全側）"}
def identify(header, path):
    found = identify_user(header, path)
    return found[0] if found is not None else None
