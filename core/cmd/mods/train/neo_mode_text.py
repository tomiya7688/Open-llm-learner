# Neo の負荷のモード（idle・responding・full）を日本語の名前（待機中・応答中・全力）にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: モードは 3 種との完全一致のみ受け付け、大文字・前後の空白・空文字は未知として ValueError にする
# 判断: モードが str でない時（None・bool・数値を含む）は TypeError にする
# 判断: 日本語の名前は仕様の表記（待機中・応答中・全力）をそのまま返す

from __future__ import annotations

# モードの符号と日本語の名前の対応（仕様の値をそのまま写す）
_MODE_LABELS = {
    "idle": "待機中",
    "responding": "応答中",
    "full": "全力",
}


# {"責務":{"mode_label":"負荷のモードの符号を日本語の名前にする"},
#  "処理":["mode が str か確かめ、違えば TypeError にする","_MODE_LABELS に符号があるか確かめ、無ければ ValueError にする","対応する日本語の名前を返す"],
#  "引数":{"mode":"負荷のモードの符号（idle・responding・full のいずれか）"},
#  "戻り値":"日本語の名前（待機中・応答中・全力のいずれか）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"mode が str でない時","ValueError":"mode が 3 種のいずれでもない時（空文字を含む）"},
#  "補足":["大文字の IDLE などは未知として扱う"]}
def mode_label(mode: str) -> str:
    # 型を先に確かめる（bool や数値は str ではないので拒否する）
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")

    # 3 種の符号に完全一致するものだけを引く
    if mode not in _MODE_LABELS:
        raise ValueError("未知の負荷のモードです: " + mode)
    return _MODE_LABELS[mode]
