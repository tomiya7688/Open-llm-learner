# 判断: 純粋関数。副作用なし。
import re

# 修飾キーの一覧（小文字で比べる）
_MODIFIERS = ("ctrl", "shift", "alt", "meta")
# 1 つの部品は英小文字と数字だけの並び
_PART_PATTERN = re.compile(r"[a-z0-9]+")


# {"責務":"操作の割り当て文字列が、修飾キーと英数字の組み合わせとして正しいか確かめる","処理":"前後の空白を除いて小文字にし、「+」で区切った各部品が英数字か修飾キーかを確かめ、修飾キー以外のキーが 1 つ以上あるかを見る","引数":"shortcut: 操作の割り当て（str）例 ctrl+shift+s","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書。正しい時は problems が空","エラー":"shortcut が str でない時は TypeError。内容が不正な時は ok が False で problems に「割り当てが不正」を入れて返す"}
def neo_shortcut_key_check(shortcut):
    # 文字列以外は拒否する
    if not isinstance(shortcut, str):
        raise TypeError("shortcut は str で指定してください")
    text = shortcut.strip().lower()
    parts = text.split("+") if text != "" else []
    valid = len(parts) > 0
    has_key = False
    for part in parts:
        # 英数字以外の部品（空の部品を含む）は不正
        if _PART_PATTERN.fullmatch(part) is None:
            valid = False
            break
        # 修飾キー以外の部品があれば、押すキーが決まっている
        if part not in _MODIFIERS:
            has_key = True
    if valid and has_key:
        return {"ok": True, "problems": []}
    # 修飾キーだけでは操作が決まらないので不正にする
    return {"ok": False, "problems": ["割り当てが不正"]}
