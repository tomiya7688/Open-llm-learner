# 判断: action が resume / fresh 以外の文字列なら ValueError、str 以外なら TypeError。reason が空白だけなら ValueError にする。
"""再開の判断の辞書を、日本語の一行の文字列にするモジュール。外部接続・ファイル書き込み・GUI は行わない。"""

# action の値と、表示に使う日本語の文言の対応
_ACTION_TEXT = {"resume": "再開します", "fresh": "最初から始めます"}


# {"責務": "再開の判断の辞書を日本語の一行の文字列にする", "処理": "action を文言に変換し、reason を「: 」で連結する", "引数": "decision: action（resume か fresh）と reason（str）を持つ dict", "戻り値": "「再開します: reason」または「最初から始めます: reason」の str", "エラー": "decision が dict でない、または action・reason が str でない場合は TypeError。キー不足、action の値が不正、reason が空白だけの場合は ValueError", "補足": "外部への接続や書き込みは行わない純粋関数"}
def resume_line(decision: dict) -> str:
    # 型の確認：decision は dict でなければならない
    if not isinstance(decision, dict):
        raise TypeError("decision は dict である必要があります")
    # 必須キーの確認
    if "action" not in decision or "reason" not in decision:
        raise ValueError("decision には action と reason が必要です")
    action = decision["action"]
    reason = decision["reason"]
    # action と reason の型の確認
    if not isinstance(action, str):
        raise TypeError("action は str である必要があります")
    if not isinstance(reason, str):
        raise TypeError("reason は str である必要があります")
    # action の値の確認（resume か fresh のみ）
    if action not in _ACTION_TEXT:
        raise ValueError(f"action は resume か fresh である必要があります: {action!r}")
    # reason が空白だけの場合は理由として意味がないため拒否する
    if reason.strip() == "":
        raise ValueError("reason は空にできません")
    return f"{_ACTION_TEXT[action]}: {reason}"
