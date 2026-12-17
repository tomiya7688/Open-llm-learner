# 判断: 検査関数のため、1〜3600 秒の範囲外や NaN・無限大は例外にせず ok=False と problems で報告する。bool と int・float 以外の型だけは TypeError にする。範囲内なら problems は空リストにする。
import math


# タイムアウト秒数の許容範囲（両端を含む）
_MIN_SECONDS = 1
_MAX_SECONDS = 3600


# {"責務": "タイムアウトの秒数の型を検査する", "処理": "bool と int・float 以外を TypeError にする", "引数": {"seconds": "検査する秒数"}, "戻り値": "なし", "エラー": {"TypeError": "float・int でない、または bool"}}
def _check_type(seconds) -> None:
    # bool は int の一種だが、秒数としては扱わないため先に弾く
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds は float または int で指定してください")


# {"責務": "タイムアウトの秒数が有限で範囲内かを確認し、問題の説明を作る", "処理": "NaN と無限大は有限でない旨を返す。有限な値は 1〜3600 の範囲を確認し、外れていれば理由を返す", "引数": {"seconds": "型が float か int と確認済みの秒数"}, "戻り値": "問題の説明の list（問題なしなら空）", "エラー": {}}
def _value_problems(seconds: float) -> list:
    # NaN と無限大は大小の比較ができないため、先に有限かを確認する
    if isinstance(seconds, float) and not math.isfinite(seconds):
        return ["タイムアウトは有限な数で指定してください"]
    # 有限な値だけを範囲で比べる
    if not (_MIN_SECONDS <= seconds <= _MAX_SECONDS):
        return [
            f"タイムアウトは {_MIN_SECONDS} 以上 {_MAX_SECONDS} 以下の秒数にしてください（指定: {seconds} 秒）"
        ]
    return []


# {"責務": "タイムアウトの秒数が 1〜3600 の有限な数かを検査する", "処理": "bool と int・float 以外は TypeError にする。NaN・無限大と範囲外は problems に理由を入れ、範囲内は問題なしとする", "引数": {"seconds": "タイムアウトの秒数。float または int を想定する"}, "戻り値": "{\"ok\": 問題がなければ True, \"problems\": 問題の説明の list}", "エラー": {"TypeError": "float・int でない、または bool"}}
def timeout_check(seconds: float) -> dict:
    # 型が違う値は大小の比較に進めないため、先に例外にする
    _check_type(seconds)
    problems = _value_problems(seconds)
    # 問題が1件もなければ ok を True にする
    return {"ok": len(problems) == 0, "problems": problems}
