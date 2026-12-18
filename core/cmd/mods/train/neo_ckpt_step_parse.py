# 判断: 名前は「ckpt-」に続けて ASCII の数字 1〜9 桁だけを許す。全角数字や前後の空白は受け付けず ValueError とする。
import re


# {"責務": "チェックポイント名から step 番号を取り出す", "処理": "名前が ckpt-（数字 1〜9 桁）に完全一致するかを確かめ、一致すれば数字部分を int にして返す", "引数": {"name": "チェックポイント名（str）。例: ckpt-000120"}, "戻り値": "step 番号（int）", "エラー": {"TypeError": "name が str でない", "ValueError": "name が ckpt-（数字 1〜9 桁）の形でない"}}
def neo_ckpt_step_parse(name: str) -> int:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 形式に完全一致する場合だけ数字部分を取り出す
    matched = re.fullmatch(r"ckpt-([0-9]{1,9})", name)
    if matched is None:
        raise ValueError("name は ckpt-（数字 1〜9 桁）の形で指定してください")
    return int(matched.group(1))
