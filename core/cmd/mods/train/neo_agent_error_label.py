# 判断: 純粋関数。副作用なし。
# 手順の失敗の種類（timeout・tool_error・policy・unknown）を表示名に変える（U9251）。
# 固定の対応表だけを使い、外部への通信・時刻の取得・保存は行わない。

_LABELS = {
    "timeout": "タイムアウト",
    "tool_error": "ツールエラー",
    "policy": "ポリシー違反",
    "unknown": "不明",
}


# {"責務":"手順の失敗の種類を表示名に変える","処理":["kind が文字列かを確かめる","対応表から表示名を引く","表にない値は ValueError にする"],"引数":{"kind":"失敗の種類の文字列（timeout・tool_error・policy・unknown）"},"戻り値":{"label":"表示名の文字列"},"エラー":"kind が文字列でない時は TypeError、表にない値の時は ValueError"}
def neo_agent_error_label(kind):
    # 文字列でない値は、表示名を推測せずに拒否する
    if not isinstance(kind, str):
        raise TypeError("失敗の種類は文字列で指定してください")
    # 対応表にない値は範囲外として拒否する
    if kind not in _LABELS:
        raise ValueError("失敗の種類が仕様の範囲外です")
    return _LABELS[kind]
