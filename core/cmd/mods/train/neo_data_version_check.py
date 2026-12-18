# 判断: 純粋関数。副作用なし。
import re

# 版の形式（「v」の後に 1 以上の整数。先頭に 0 は付けない）
_VERSION_PATTERN = re.compile(r"v[1-9][0-9]*")

# {"責務":"データの版が「v」と 1 以上の整数の形かを検査する","処理":"str か確かめ、「v」に 1 以上の整数（先頭に 0 を付けない）が続く形なら合格にし、それ以外は問題を記録する","引数":{"version":"データの版（str、例: v12）"},"戻り値":"{\"ok\": bool, \"problems\": list} の辞書","エラー":{"TypeError":"version が str でない"}}
def neo_data_version_check(version: str) -> dict:
    # 型を先に確かめる
    if not isinstance(version, str):
        raise TypeError("version は str で指定してください")
    # 全体一致で形式を確かめる
    if _VERSION_PATTERN.fullmatch(version):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["版の形式が不正"]}
