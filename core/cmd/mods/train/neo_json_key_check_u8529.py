# 判断: キー名は全体一致（fullmatch）で判定する。末尾の改行を許す「$」の挙動を避け、「abc\n」は不合格にする。不合格は ValueError ではなく problems を持つ辞書で返す。
import re


# 許可するキー名の形式（先頭は英字かアンダースコア、以降は英数字かアンダースコア）
_KEY_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


# {"責務": "JSON のキー名が許可された形式に合うかを確認する", "処理": "キー名全体が先頭は英字かアンダースコア、以降は英数字かアンダースコアの形に一致するかを調べ、結果を ok と problems で返す", "引数": {"key": "確認するキー名（str）"}, "戻り値": "合えば {\"ok\": true, \"problems\": []}、合わなければ {\"ok\": false, \"problems\": [理由の文字列]}", "エラー": {"TypeError": "key が str でない"}}
def json_key_check_u8529(key: str) -> dict:
    # 型を先に確認する
    if not isinstance(key, str):
        raise TypeError("key は str で指定してください")
    # 全体が形式に一致すれば合格にする
    if _KEY_PATTERN.fullmatch(key):
        return {"ok": True, "problems": []}
    # 不一致なら理由を一つ添えて不合格にする
    return {
        "ok": False,
        "problems": ["キー名が ^[A-Za-z_][A-Za-z0-9_]*$ に合いません"],
    }
