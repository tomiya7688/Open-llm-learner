# 判断: 純粋関数。副作用なし。規則に合わない場合は problems に短い理由を 1 件入れる。
import re

# 層の名前の規則（先頭は英字かアンダースコア、続きは英数字・アンダースコア・ドット、全体 1〜128 字）
_LAYER_NAME_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_.]{0,127}")


# {"責務": "層の名前が規則に合うかを検査する", "処理": "名前が規則の正規表現に全体一致すれば ok、合わなければ problems に理由を入れる", "引数": {"name": "層の名前。str（空文字を含む）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "name が str でない"}}
def layer_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 文字列全体が規則に一致するかを確認する（末尾の改行を許さないため fullmatch を使う）
    if _LAYER_NAME_PATTERN.fullmatch(name) is not None:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["層の名前が規則に合わない"]}
