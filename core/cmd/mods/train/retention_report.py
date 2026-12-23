# チェックポイント保持の dry run 報告。plan_retention の結果を、人が読める日本語の文にする（ファイルには触れない）。
# {"責務":{"module":"保持計画を日本語の報告文にする。消さない"},
#  "処理":["plan_retention で残す・消す候補を決める","上限・残す一覧・削除候補を文にまとめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
from checkpoint_retention import plan_retention


# {"責務":{"report_retention":"保持上限に対して残すもの・消す候補を日本語の報告文にする（dry run。実際には消さない）"},
#  "処理":["plan_retention で残す・消す候補を決める（検査エラーはそのまま伝える）","1 行目に件数と合計バイトの上限を書く","残す一覧と削除候補の一覧を名前の「、」区切りで書く","候補が無い時は「削除候補: なし」と書く"],
#  "引数":{"checkpoints":"{name: str, step: int, bytes: int} の list（plan_retention と同じ）","max_count":"残す最大件数（plan_retention と同じ検査）","max_total_bytes":"残す合計バイトの上限（plan_retention と同じ検査）"},
#  "戻り値":{"text":"複数行の日本語の報告文。1 行目は保存の上限、2 行目は残す一覧、3 行目は削除候補"},
#  "副作用":{"ファイル":"なし。読むことも消すこともしない"},
#  "エラー":"plan_retention が投げる ValueError をそのまま伝える",
#  "補足":["残す一覧が空（checkpoints が空）の時は「残す: なし」と書く","削除候補は実際には消さないことを文に明記する"]}
def report_retention(checkpoints, max_count, max_total_bytes):
    # 先に計画を立てる。不正な引数はここで ValueError になり、報告文は作らない
    plan = plan_retention(checkpoints, max_count, max_total_bytes)
    keep = plan["keep"]
    delete = plan["delete"]

    lines = [f"保存の上限: 件数 {max_count}・合計 {max_total_bytes} バイト"]
    lines.append("残す: " + ("、".join(keep) if keep else "なし"))
    if delete:
        lines.append("削除候補（実際には消しません）: " + "、".join(delete))
    else:
        lines.append("削除候補: なし")
    return "\n".join(lines)
