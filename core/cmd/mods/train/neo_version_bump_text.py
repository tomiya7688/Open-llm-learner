# 判断: 版は「数字.数字.数字」の完全一致だけを受け付け、上げる部位は patch・minor・major に限る。上位を上げた時は下位を 0 に戻す。
import re


PARTS = ("patch", "minor", "major")  # 上げてよい部位
VERSION_PATTERN = re.compile(r"([0-9]+)\.([0-9]+)\.([0-9]+)")  # X.Y.Z の形式（ASCII 数字のみ）


# {"責務": "版の文字列を指定の部位で一つ上げる", "処理": "X.Y.Z を三つの数字に分解し、指定部位を 1 増やして下位を 0 に戻し、組み直す", "引数": {"version": "形式 X.Y.Z の版の文字列", "part": "上げる部位。patch（既定）・minor・major のいずれか"}, "戻り値": "上げた後の版の文字列", "エラー": {"TypeError": "version または part が文字列でない", "ValueError": "part が未知、または version が X.Y.Z の形式でない"}}
def bump_version_text(version: str, part: str = "patch") -> str:
    # 型を先に確認する
    if not isinstance(version, str) or not isinstance(part, str):
        raise TypeError("version と part は文字列で指定してください")
    if part not in PARTS:
        raise ValueError("part は patch・minor・major のいずれかにしてください")
    # 前後の空白や余分な区切りを許さないよう完全一致で確認する
    match = VERSION_PATTERN.fullmatch(version)
    if match is None:
        raise ValueError("version は X.Y.Z の形式にしてください")
    major, minor, patch = (int(v) for v in match.groups())
    # 上げた部位より下位は 0 に戻す
    if part == "major":
        major, minor, patch = major + 1, 0, 0
    elif part == "minor":
        minor, patch = minor + 1, 0
    else:
        patch += 1
    return f"{major}.{minor}.{patch}"
