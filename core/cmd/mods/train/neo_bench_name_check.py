# 判断: 純粋関数。副作用なし。
# {"責務":"ベンチマーク名の形式を検査する","処理":"英小文字・数字・ハイフンだけで 1〜64 字かを正規表現で確かめ、合えば ok、違えば「名前の形式が違う」を problems に入れる","引数":"name: ベンチマーク名（str）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"str でない時は TypeError"}
import re

_NAME_PATTERN = re.compile(r"[a-z0-9-]{1,64}")


def neo_bench_name_check(name):
    # 型を先に確かめる
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 改行を許さないよう fullmatch で全体を照合する
    if _NAME_PATTERN.fullmatch(name):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["名前の形式が違う"]}
