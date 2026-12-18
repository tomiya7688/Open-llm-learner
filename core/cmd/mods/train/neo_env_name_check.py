# 判断: 環境変数名は正規表現を re.fullmatch で判定する。末尾の改行で誤って通らないよう $ は使わない。型違いは TypeError とする。
import re


# {"責務": "環境変数名の形式を判定する", "処理": "name が「大文字で始まり、大文字・数字・_ のみ」の形なら True を返す", "引数": {"name": "判定する環境変数名（str）"}, "戻り値": "形式に合えば True、合わなければ False", "エラー": {"TypeError": "name が str でない"}}
def env_name_check(name: str) -> bool:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 全体一致で判定する（末尾の改行を許さない）
    return re.fullmatch(r"[A-Z][A-Z0-9_]*", name) is not None
