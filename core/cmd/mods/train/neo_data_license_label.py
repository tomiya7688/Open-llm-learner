# 判断: 純粋関数。副作用なし。


# ライセンスの符号と表示名の対応表
_LICENSE_LABELS = {"own": "自作", "cc0": "CC0", "cc_by": "CC BY", "cc_by_sa": "CC BY-SA", "other": "その他"}


# {"責務":"データのライセンスの符号を表示名にする","処理":"str 型を確認し、対応表（own・cc0・cc_by・cc_by_sa・other）から表示名を引く。対応しない符号は ValueError","引数":{"code":"ライセンスの符号（str、own・cc0・cc_by・cc_by_sa・other のいずれか）"},"戻り値":"表示名（str）","エラー":{"TypeError":"code が str でない（bool を含む）","ValueError":"code が対応表のいずれの符号でもない"}}
def neo_data_license_label(code: str) -> str:
    # 型を先に確認する（bool は除外する）
    if isinstance(code, bool) or not isinstance(code, str):
        raise TypeError("code は str で指定してください")
    # 対応表に無い符号は仕様どおり ValueError にする
    if code not in _LICENSE_LABELS:
        raise ValueError("ライセンスの符号が不正です: own・cc0・cc_by・cc_by_sa・other のいずれかを指定してください")
    return _LICENSE_LABELS[code]
