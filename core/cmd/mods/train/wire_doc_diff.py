# 文書差分の処理を実行用の操作名で包む。doc_diff.diff_lines を呼び、結果を {"diff": ...} にして返す。
import doc_diff

OP_NAME = "utility_doc_diff_op"  # この操作の名前。呼び出し側が操作を選ぶ時に使う


# {"責務": "旧文書と新文書の差分を計算し、結果を diff キーの辞書で返す", "処理": "params が辞書であることと old・new の存在を確かめ、doc_diff.diff_lines(old, new) の結果を diff に入れて返す。params は書き換えない", "引数": "params: old（旧文書の文字列）と new（新文書の文字列）を持つ辞書", "戻り値": "{\"diff\": doc_diff.diff_lines の戻り値の行の列}", "フィールド": "なし", "副作用": "なし", "エラー": "params が辞書でない時は TypeError。old または new が無い時は ValueError。文字列でない値は doc_diff.diff_lines が TypeError を送出する", "補足": "入力の辞書は読むだけで変更しない。差分の計算は doc_diff.diff_lines に任せる"}
def run(params: dict) -> dict:
    # 入力は辞書だけを受け付ける。他の型では必要なキーを探せない
    if not isinstance(params, dict):
        raise TypeError("params は辞書で渡してください")
    # 比べる 2 つの文書は必須。片方でも無ければ比較できない
    if "old" not in params or "new" not in params:
        raise ValueError("params には old と new の両方が必要です")
    # 差分の計算は doc_diff に任せ、結果を決まった形で包む
    result = doc_diff.diff_lines(params["old"], params["new"])
    return {"diff": result}
