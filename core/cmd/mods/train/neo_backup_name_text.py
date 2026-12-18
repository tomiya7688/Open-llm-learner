# 判断: 日時は 14 桁の ASCII 数字だけを受け付ける。全角数字や区切り付きの文字列は ValueError とし、保存ステップは 0 以上の int に限る。
DIGITS = "0123456789"


# {"責務": "保存ステップと日時から退避用の名前を作る", "処理": "step の範囲と stamp の桁数・数字だけを確認し、「backup-ステップ-日時」を組み立てる", "引数": {"step": "保存ステップの int。0 以上", "stamp": "日時の文字列。ASCII の数字 14 桁（例: 20260101120000）"}, "戻り値": "「backup-ステップ-日時」の形の str", "エラー": {"TypeError": "step が int でない、または bool。stamp が str でない", "ValueError": "step が負、または stamp が 14 桁の ASCII 数字でない"}}
def neo_backup_name_text(step: int, stamp: str) -> str:
    # bool は int として扱わないため先に拒否する
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    if not isinstance(stamp, str):
        raise TypeError("stamp は str で指定してください")
    # 保存ステップは 0 以上に限る
    if step < 0:
        raise ValueError("step は 0 以上である必要があります")
    # 日時は ASCII の数字 14 桁だけを受け付ける
    if len(stamp) != 14 or any(ch not in DIGITS for ch in stamp):
        raise ValueError("stamp は数字 14 桁で指定してください")
    return f"backup-{step}-{stamp}"
