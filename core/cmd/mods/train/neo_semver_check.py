# 判断: None や数値など str 以外は TypeError。空文字は形式不正として problems に入れる。事前リリースは「-rc.番号」だけを許し、他の語（beta など）は形式不正とする。
import re

# 形の大枠を見る正規表現。数字は [0-9] と書き、全角などの Unicode 数字を通さないようにする。
# グループは major, minor, patch, rc（rc は無い場合 None）の順になる。
_SEMVER_FORM = re.compile(r"([0-9]+)\.([0-9]+)\.([0-9]+)(?:-rc\.([0-9]+))?")

# 問題の名前。グループの並びと同じ順に対応させる。
_PART_NAMES = ("major", "minor", "patch", "rc")


# {"責務": "バージョン文字列が 1.2.3 または 1.2.3-rc.1 の形かを検査する", "処理": "形を fullmatch で確かめ、各数字の先頭 0 を個別に調べて問題を集める", "引数": {"version": "検査するバージョン文字列"}, "戻り値": "ok（問題なしなら True）と problems（問題の説明の list）を持つ dict", "エラー": {"TypeError": "version が str でない"}}
def check_semver(version: str) -> dict:
    # 型を先に確認する。None や数値を文字列として扱わないため
    if not isinstance(version, str):
        raise TypeError("version は str で指定してください")
    # 形が合わなければ、以降の数字の検査は意味がないので打ち切る
    # fullmatch を使うのは、re.match + $ だと末尾の改行を許してしまうため
    m = _SEMVER_FORM.fullmatch(version)
    if m is None:
        return {"ok": False, "problems": ["形式が 1.2.3 または 1.2.3-rc.1 ではありません"]}
    problems = []
    for part_name, digits in zip(_PART_NAMES, m.groups()):
        # rc が無い場合は None なので、その部分は調べない
        if digits is None:
            continue
        # 先頭 0 は「0」単独だけ許す。「01」のような表記は同じ版を別の文字列にしてしまい、比較の揺れを生むため不可
        if len(digits) > 1 and digits.startswith("0"):
            problems.append(f"{part_name} の数字に先頭の 0 があります")
    # 問題が 1 つも無い時だけ ok にする
    return {"ok": not problems, "problems": problems}
