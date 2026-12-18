# 判断: 純粋関数。副作用なし。
# 手順の失敗の種類が仕様の範囲内か検査する（U9252）。
# 固定の一覧だけを使い、外部への通信・時刻の取得・保存は行わない。

_KINDS = ("timeout", "tool_error", "policy", "unknown")


# {"責務":"手順の失敗の種類が timeout・tool_error・policy・unknown のいずれかか検査する","処理":["kind が文字列かを確かめる","一覧に含まれるか調べる","含まれなければ problems に入れる"],"引数":{"kind":"失敗の種類の文字列"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"kind が文字列でない時は TypeError"}
def neo_agent_error_check(kind):
    # 文字列でない値は検査せずに拒否する
    if not isinstance(kind, str):
        raise TypeError("失敗の種類は文字列で指定してください")
    problems = []
    # 一覧にない値は問題として記録する
    if kind not in _KINDS:
        problems.append("失敗の種類は timeout・tool_error・policy・unknown のいずれかにしてください")
    return {"ok": not problems, "problems": problems}
