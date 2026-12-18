# 判断: 純粋関数。副作用なし。
# {"責務":"初期化の対象の名前から、初期値に戻したことを伝える文を作る","処理":"名前の型と空でなさを確かめ、前後の空白を除いて「を初期値に戻した」を付ける","引数":"name: 初期化の対象の名前（str、空でない）","戻り値":"「名前を初期値に戻した」の形の str","エラー":"name が str でない時は TypeError、空（空白だけを含む）の時は ValueError"}
def neo_settings_reset_text(name):
    # 文字列以外は推測せずに拒否する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    trimmed = name.strip()
    # 空の名前では何を戻したか伝えられないので拒否する
    if trimmed == "":
        raise ValueError("name は空でない文字列で指定してください")
    return trimmed + "を初期値に戻した"
