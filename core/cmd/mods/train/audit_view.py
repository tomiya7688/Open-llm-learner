# 監査記録（audit.jsonl）を、期間・利用者・操作の種類で絞って閲覧する読み取り専用の関数（U1302）。
# {"責務":{"module":"audit_log.search_records を呼び、画面用の絞り込み条件だけを受け付ける。記録を書き換えない"},
#  "処理":["期間・利用者・操作の 3 条件だけを受け付け、結果の条件は持たない","条件の検査は search_records に任せる","読むだけで、書込み・削除・切り詰めの経路を持たない"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"読むだけ"},
#  "エラー":"条件の形が不正、または記録を読めない時は audit_log.AuditError",
#  "補足":["画面に出す利用者名は記録のまま。個人情報（氏名・メール）は記録に入らない設計（U701）"]}
import audit_log

# {"責務":{"view_audit":"監査記録を期間・利用者・操作で絞り、新しい側から limit 件を記録順に返す（U1302）"},
#  "処理":["audit_log.search_records に条件をそのまま渡す（期間は since 以上・until 以下、操作は完全一致）","件数の上限と検査は search_records に従う"],
#  "引数":{"path":"記録ファイルのパス","since":"開始時刻 YYYY-MM-DDTHH:MM:SSZ（None は絞らない）","until":"終了時刻（同形式。None は絞らない）",
#          "user":"利用者名（None は絞らない）","op":"操作名の完全一致（例 /ops/train。None は絞らない）","limit":"件数（1〜1000。既定 100）"},
#  "戻り値":{"records":"条件に合う記録の辞書のリスト（条件に合う物が無ければ空のリスト）"},
#  "副作用":{"ファイル":"読むだけで書き換えない"},
#  "エラー":{"AuditError":"条件の形が不正（since > until を含む）、または読めない"}}
def view_audit(path, since=None, until=None, user=None, op=None, limit=audit_log.SEARCH_LIMIT_DEFAULT):
    # 絞り込みは既存の検索に任せ、ここでは読み取り専用の経路だけを公開する
    return audit_log.search_records(path, user=user, op=op, since=since, until=until, limit=limit)
