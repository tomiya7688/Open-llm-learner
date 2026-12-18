# 判断: 純粋関数。副作用なし。
import datetime


# {"責務": "モデルの説明書の版と作成日を表示用の一行にする", "処理": "version と created の型と範囲を確かめ、「版 N（作成 日付）」の形の文字列を返す", "引数": {"version": "説明書の版（1 以上の int）", "created": "作成日（YYYY-MM-DD 形式の実在する日付の str）"}, "戻り値": "「版 N（作成 日付）」の形の文字列", "エラー": {"TypeError": "version が int でない（bool を含む）、または created が str でない", "ValueError": "version が 1 未満、または created の形式が違う、または実在しない日付"}}
def neo_model_card_version_text(version: int, created: str) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(version, bool) or not isinstance(version, int):
        raise TypeError("version は int で指定してください")
    if not isinstance(created, str):
        raise TypeError("created は str で指定してください")
    # 版の範囲を確認する
    if version < 1:
        raise ValueError("version は 1 以上である必要があります")
    # 形式（数字 4-2-2 桁、ハイフン区切り）を確かめる
    parts = created.split("-")
    if len(parts) != 3:
        raise ValueError("created は YYYY-MM-DD の形式で指定してください")
    year, month, day = parts
    if len(year) != 4 or len(month) != 2 or len(day) != 2:
        raise ValueError("created は YYYY-MM-DD の形式で指定してください")
    if not all(p.isascii() and p.isdigit() for p in parts):
        raise ValueError("created は YYYY-MM-DD の形式で指定してください")
    # 実在する日付かを確かめる（2 月 30 日などを除く）
    try:
        datetime.date(int(parts[0]), int(parts[1]), int(parts[2]))
    except ValueError as exc:
        raise ValueError("created は実在する日付で指定してください") from exc
    return f"版 {version}（作成 {created}）"
