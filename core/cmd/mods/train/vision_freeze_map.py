"""既定プリセットの凍結（freeze）欄を、vision_freeze の学習方法（linear・lora・full）へ対応付ける。

docs/design/vision-task-heads.md の 8 節（V05）に対応する。
純粋な変換だけを行い、学習の起動・ファイルの読み書き・通信は行わない。
"""

from vision_preset_config import _FREEZE_TO_MODE
from vision_presets import vision_preset

# {"責務":{"_FREEZE_VALUE_TO_MODE":"凍結の値（表の freeze 欄）を vision_freeze の学習方法へ対応させる対応表"},
#  "処理":["linear_probe と lora は vision_preset_config の対応をそのまま使う","all は SAM 2 の凍結（指定だけ使う）。エンコーダを凍結しヘッドだけ学習する linear に寄せる"],
#  "補足":"all の対応は設計書 8 節（V05）の決定。vision_preset_config の _FREEZE_TO_MODE には追加しない（既存の試験が all を含まないことを固定しているため）。"}
_FREEZE_VALUE_TO_MODE = {
    # 線形の試験は、既存の対応（vision_preset_config）をそのまま使う
    "linear_probe": _FREEZE_TO_MODE["linear_probe"],
    # LoRA は既存の対応をそのまま使う
    "lora": _FREEZE_TO_MODE["lora"],
    # SAM 2 の all は、エンコーダ凍結でヘッドだけ学習する linear に当てる（既定の方法と同じ軽さ）
    "all": "linear",
}


# {"責務":{"map_freeze":"既定プリセット名から vision_freeze の学習方法の名前（linear・lora・full のいずれか）を返す"},
#  "処理":["vision_preset で名前を検査する（未知は拒否される）","表の freeze 欄の値を取り出す","_FREEZE_VALUE_TO_MODE で学習方法へ対応させる"],
#  "引数":{"name":"既定プリセット名（表の 5 件のいずれか）"},
#  "戻り値":{"mode":"vision_freeze.SUPPORTED_MODES に含まれる学習方法の名前"},
#  "副作用":"なし。表は変更しない",
#  "エラー":"名前が既知でない、文字列でない時は ValueError（vision_preset からそのまま伝える）。対応が無い freeze 値は ValueError"}
def map_freeze(name):
    # 既知の名前かどうかを vision_preset で確かめる（未知の名前はここで ValueError になる）
    row = vision_preset(name)

    # 表の凍結欄の値から学習方法を引く。対応が無い値は表と対応表のずれなので拒否する
    freeze = row["freeze"]
    if freeze not in _FREEZE_VALUE_TO_MODE:
        raise ValueError("凍結の対応が未定義です: {!r}".format(freeze))

    return _FREEZE_VALUE_TO_MODE[freeze]
