# 判断: 改行を含む行は問題として記録する（JSONL は 1 行に 1 つの JSON が前提）。空文字は解析できない行として扱い、JSON として正しくても dict でない値（配列・数値・文字列など）は問題にする。
import json

# 解析で起こりうるエラーの種類。RecursionError は極端に深いネストの時に出るため、JSON の不正と同じく拾う
PARSE_ERRORS = (ValueError, RecursionError)


# {"責務": "JSONL の 1 行が単一の JSON オブジェクトかを検査する", "処理": "型を確認し、改行の有無を見て、JSON として解析し、dict かを確かめてキー一覧を作る", "引数": {"line": "検査する 1 行の文字列"}, "戻り値": "ok（問題なしなら True）、problems（問題の日本語文のリスト）、keys（dict のキーをソートした一覧。解析できない時は空リスト）を持つ dict", "エラー": {"TypeError": "line が str でない"}}
def check_jsonl_line(line: str) -> dict:
    # 型違いは検査の前に止める。None や bytes を文字列として扱うと結果が誤解を招くため
    if not isinstance(line, str):
        raise TypeError("line は str で指定してください")

    problems = []
    # 改行があると 1 行 1 レコードの前提が崩れるため、解析の前に記録する。解析は続けてキーを返す
    if "\n" in line or "\r" in line:
        problems.append("改行を含みます（JSONL は 1 行に 1 つの JSON にしてください）")

    # 解析に失敗したら、キーは作れないので空リストのまま問題だけを返す
    keys: list = []
    try:
        value = json.loads(line)
    except PARSE_ERRORS:
        problems.append("JSON として解析できません")
        return {"ok": False, "problems": problems, "keys": keys}

    # 配列・数値・文字列などは JSON として正しくても、JSONL の 1 行としては扱えない
    if not isinstance(value, dict):
        problems.append("オブジェクト（dict）ではありません")
    else:
        # キーは並べ替えて返し、同じ行なら何度呼んでも同じ結果になるようにする
        keys = sorted(value.keys())

    return {"ok": not problems, "problems": problems, "keys": keys}
