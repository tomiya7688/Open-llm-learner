# 画像向けの既定プリセット 5 件を、学習の設定（arch・head・freeze）の辞書へ変換する（docs/design/vision-task-heads.md の 5 の表）。
# 外部への通信・ファイルの読み書き・学習の起動は行わない（純粋な変換だけを行う）。
# {"責務":{"module":"既定のプリセット名を arch・head・freeze の学習設定の辞書へ変換する"},
#  "処理":["vision_presets の表を名前で引く","プリセットごとの構成（arch）を対応表から引く","head と freeze は表の値をそのまま使う"],
#  "補足":"学習本体（trainer.py）はこの辞書を読むだけで、この関数からは呼ばない。凍結の値の検査は vision_freeze 側で行う。"}

from vision_presets import vision_preset

# プリセット名から構成（arch）への対応。設計書 5 の表の「構成」欄に対応させる。
# 値は学習設定の識別子（モデルの系統名）。
_ARCH_BY_NAME = {
    # DINOv2 + 線形（softmax）
    "写真を種類で分ける（既定）": "dinov2",
    # DINOv2 + 線形（sigmoid）
    "複数の種類を付ける": "dinov2",
    # DINOv2 + 軽いヘッド
    "物の塗り分け（軽い）": "dinov2",
    # SAM 2
    "指で指定して切り出す": "sam2",
    # Mask2Former
    "決まった種類の塗り分け（高精度）": "mask2former",
}

# 凍結の値（表の freeze）から vision_freeze の学習方法への対応。
# 対応が無いもの（"all"）は、vision_freeze が扱う 3 通りに当てはまらないため含めない。
_FREEZE_TO_MODE = {
    "linear_probe": "linear",
    "lora": "lora",
}


# {"責務":{"preset_to_config":"既定プリセット名から arch・head・freeze の学習設定の辞書を作る"},
#  "処理":["vision_preset で表の行を新しい辞書として得る（未知の名前はここで拒否される）","構成の対応表から arch を引く","head と freeze を表の値のまま詰める"],
#  "引数":{"name":"既定プリセット名（表の 5 件のいずれか）"},
#  "戻り値":{"config":"arch・head・freeze の 3 欄を持つ新しい辞書（呼び出しごとに別の辞書）"},
#  "副作用":"なし。表は変更しない",
#  "エラー":"名前が既知でない、文字列でない時は ValueError（vision_preset からそのまま伝える）"}
def preset_to_config(name):
    # 表の行を取得する。未知の名前は vision_preset が ValueError を投げる
    row = vision_preset(name)

    # 構成は対応表から引く。表と対応表がずれていた場合は内部の不整合として ValueError にする
    if name not in _ARCH_BY_NAME:
        raise ValueError("構成が未定義のプリセットです: {!r}".format(name))

    return {
        "arch": _ARCH_BY_NAME[name],
        "head": row["head"],
        "freeze": row["freeze"],
    }
