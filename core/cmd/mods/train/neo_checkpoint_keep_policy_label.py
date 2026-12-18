# 判断: 純粋関数。副作用なし。
# チェックポイントの保存方針を日本語の表示名にする（U9110）。外部への通信・保存は行わない。

# 保存方針の英語名と表示名の対応。ここにない値は拒否する
_POLICY_LABELS = {
    "latest": "最新のみ",
    "best": "最良のみ",
    "every": "定期的に",
}


# {"責務":"保存の方針を日本語の表示名にする","処理":"方針が latest・best・every のいずれかなら対応する表示名を返し、それ以外は拒否する","引数":"policy: 保存の方針（str、latest・best・every のいずれか）","戻り値":"表示名（str）","エラー":"文字列でない時は TypeError、知らない方針の時は ValueError"}
def checkpoint_keep_policy_label(policy):
    # 文字列でない値は推測せずに拒否する
    if not isinstance(policy, str):
        raise TypeError("保存の方針は文字列で指定してください")
    # 大文字小文字の違いも含め、表にない値は拒否する
    if policy not in _POLICY_LABELS:
        raise ValueError("保存の方針は latest・best・every のいずれかです")
    return _POLICY_LABELS[policy]
