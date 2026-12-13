# 利用者ごとの学習の回数と成果物の容量の上限（U945）。上限の無い利用者・admin は今と同じ動き。
# {"責務":{"module":"利用者ごとの上限（1 日の学習の開始回数・成果物の合計バイト数）を設定ファイルから読み、学習の開始を許すかを判定する"},
#  "処理":["上限の設定ファイル（JSON）を読み、形と値を検査する","監査記録から今日の学習の開始回数（拒否された分を除く）を数える","成果物フォルダの合計バイトを数える","admin と上限の無い利用者は判定しない"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"読むだけ（拒否の記録は serve_main が監査へ追記する）"},
#  "エラー":"設定の形・値の誤りは ValueError（起動時に拒否する）",
#  "補足":["設定の形は {\"version\":1,\"users\":{名前:{\"daily_runs\":整数,\"max_bytes\":整数,\"artifact_dir\":フォルダ}}}。項目は省略できる（省略は上限なし）",
#          "成果物には利用者の所有の記録が無いため、容量は利用者ごとの artifact_dir の中のファイルの大きさの合計で数える",
#          "1 日は UTC の 0 時から。拒否は既存の成果物を消さない"]}
import datetime
import json
import os

import audit_log
import gpu_queue
import learn_files
import tokens
import user_tokens

QUOTA_ENV = "OLL_SERVE_QUOTA_FILE"  # 上限の設定ファイルのパス。無ければ上限を使わない（U945）
START_OP = "/ops/train"  # 1 日の回数を数える学習の開始の操作名
REJECT_OP = "/quota/train"  # 上限で拒否した事実を残す操作名（拒否の行だけに使う）
LIMIT_KEYS = ("daily_runs", "max_bytes", "artifact_dir")  # 利用者ごとに書ける項目


# {"責務":{"_is_count":"値が 0 以上の整数（bool を除く）かを調べる"},"引数":{"value":"調べる値"},"戻り値":{"ok":"整数なら True"},"エラー":"なし"}
def _is_count(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


# {"責務":{"load_quota":"上限の設定ファイルを読み、利用者ごとの上限の表を返す（U945）"},
#  "処理":["JSON として読み、version・users の形を検査する","各利用者の名前と項目（既知の項目だけ・値の形）を検査する","項目が無い上限は None として揃える"],
#  "引数":{"path":"設定ファイルのパス"},"戻り値":{"quotas":"名前から {daily_runs,max_bytes,artifact_dir} への辞書"},
#  "副作用":{"ファイル":"読むだけ"},"エラー":{"ValueError":"読めない・形や値が不正（値は理由に含めない）"}}
def load_quota(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError) as exc:
        raise ValueError(f"上限の設定を読めません: {type(exc).__name__}")
    users = doc.get("users") if isinstance(doc, dict) else None
    if not isinstance(doc, dict) or doc.get("version") != 1 or not isinstance(users, dict):
        raise ValueError("上限の設定の形が不正です")
    quotas = {}
    for name, rec in users.items():
        if not tokens.NAME_RE.match(name) or not isinstance(rec, dict) or not set(rec) <= set(LIMIT_KEYS):
            raise ValueError("上限の設定の項目が不正です")
        daily, max_bytes, artifact_dir = rec.get("daily_runs"), rec.get("max_bytes"), rec.get("artifact_dir")
        if (daily is not None and not _is_count(daily)) or (max_bytes is not None and not _is_count(max_bytes)) \
                or (artifact_dir is not None and not (isinstance(artifact_dir, str) and artifact_dir.strip())):
            raise ValueError("上限の設定の値が不正です")
        quotas[name] = {"daily_runs": daily, "max_bytes": max_bytes, "artifact_dir": artifact_dir}
    return quotas


# {"責務":{"accepted_starts_today":"監査記録から、今日（UTC）の利用者の学習の開始回数を数える（拒否された分を除く）"},
#  "処理":["記録の開始（/ops/train・開始）の数を数える（要求の時点で 開始 は既に書かれている）","上限で拒否した行（/quota/train・失敗）の数を引く"],
#  "引数":{"audit_path":"監査記録のパス","user":"利用者名","now":"基準の時刻（省略時は今）"},
#  "戻り値":{"count":"この要求を含む、今日受理した学習の開始回数"},"副作用":{"ファイル":"監査記録を読むだけ"},
#  "エラー":{"AuditError":"監査記録を読めない"},
#  "補足":["要求の 開始 は監査で先に書かれるので、戻り値はこの要求を含む数になる"]}
def accepted_starts_today(audit_path, user, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    since = now.strftime("%Y-%m-%dT00:00:00Z")
    rows = [r for r in audit_log.read_records(audit_path) if r["user"] == user and r["time"] >= since]
    starts = sum(1 for r in rows if r["op"] == START_OP and r["result"] == "開始")
    rejects = sum(1 for r in rows if r["op"] in (REJECT_OP, gpu_queue.WAIT_OP) and r["result"] == "失敗")  # 順番待ちの行も回数に数えない（U944）
    return starts - rejects


# {"責務":{"artifact_bytes":"利用者の成果物フォルダの合計バイトを返す（上限の項目が無ければ 0）"},
#  "処理":["artifact_dir が無ければ 0","フォルダが無ければ 0、あれば learn_files.dir_size で数える"],
#  "引数":{"rec":"利用者の上限の項目"},"戻り値":{"size":"合計バイト"},"副作用":{"ファイル":"読むだけ"},"エラー":"なし"}
def artifact_bytes(rec):
    folder = rec.get("artifact_dir")
    if not folder or not os.path.isdir(folder):
        return 0
    return learn_files.dir_size(folder)


# {"責務":{"check_quota":"学習の開始を許すかを、利用者の上限に照らして判定する（U945）"},
#  "処理":["admin は判定しない（許可）","上限の表に無い利用者は許可（今と同じ）","今日の開始回数が daily_runs を超えたら拒否する（理由は日本語）","成果物の合計が max_bytes を超えていたら拒否する（理由は日本語）"],
#  "引数":{"user":"利用者名","role":"admin か user","starts_today":"今日受理した開始回数（この要求を含む）","artifact_bytes":"成果物の合計バイト","quotas":"load_quota の戻り値"},
#  "戻り値":{"allowed":"許可なら True","reason":"拒否の時の日本語の理由（許可なら None）"},"副作用":"なし","エラー":"なし",
#  "補足":["理由には上限を超えた旨と管理者への連絡を書く。既存の成果物は消さない"]}
def check_quota(user, role, starts_today, artifact_bytes_now, quotas):
    rec = quotas.get(user)
    if role == user_tokens.ROLE_ADMIN or rec is None:
        return True, None
    if rec["daily_runs"] is not None and starts_today > rec["daily_runs"]:
        return False, (f"1 日の学習の開始回数の上限（{rec['daily_runs']} 回）を超えたため、学習を始めません。"
                       "管理者に連絡してください。既存の成果物は消えていません。")
    if rec["max_bytes"] is not None and artifact_bytes_now > rec["max_bytes"]:
        return False, (f"成果物の合計の上限（{rec['max_bytes']} バイト）を超えているため、学習を始めません"
                       f"（現在 {artifact_bytes_now} バイト）。管理者に連絡してください。既存の成果物は消えていません。")
    return True, None
