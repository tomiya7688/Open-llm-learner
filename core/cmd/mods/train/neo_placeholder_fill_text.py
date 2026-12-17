# 判断: 置換は "{name}" の完全一致だけを対象にする。テンプレートに無いキーは何もしない（残す）。引数が str でない場合は TypeError とする。


# {"責務": "テンプレート中の差し込み位置を値で置き換える", "処理": "\"{name}\" をすべて value に置換した新しい str を返す。テンプレートに無いキーは変更しない", "引数": {"template": "テンプレート（str）", "name": "差し込み位置の名前（str）。波括弧は含めない", "value": "差し込む値（str）"}, "戻り値": "置換後のテンプレート（str）", "エラー": {"TypeError": "template・name・value のいずれかが str でない"}}
def neo_placeholder_fill_text(template: str, name: str, value: str) -> str:
    # 型を先に確認する
    if not isinstance(template, str) or not isinstance(name, str) or not isinstance(value, str):
        raise TypeError("template・name・value は str で指定してください")
    # 波括弧で囲んだ名前を値で置き換える
    return template.replace("{" + name + "}", value)
