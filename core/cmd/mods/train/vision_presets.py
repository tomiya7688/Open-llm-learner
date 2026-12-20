# 画像向けの既定プリセット 5 件を、学習の設定の辞書へ変換する（docs/design/vision-task-heads.md の 5 の表）。
# 外部への通信・ファイルの読み書き・学習の起動は行わない（純粋な変換だけを行う）。
# {"責務":{"module":"既定のプリセット名を task・head・freeze の学習設定の辞書へ変換する"},
#  "処理":["既定のプリセット表を持つ","名前から表の行を引く","上級者の上書きは凍結の欄などに限って反映する"],
#  "補足":"学習本体（trainer.py）はこの辞書を読むだけで、この関数からは呼ばない。"}

import copy

# 既定のプリセット表。表の順序をそのまま保つ（一覧の順序に使う）。
# 値は学習設定の識別子。表の「凍結」欄は freeze に対応させる。
_PRESETS = {
    # 写真を種類で分ける（既定）: DINOv2 + 線形（softmax）、凍結は線形の試験のみ
    "写真を種類で分ける（既定）": {
        "task": "classification",
        "head": "linear_softmax",
        "freeze": "linear_probe",
    },
    # 複数の種類を付ける: DINOv2 + 線形（sigmoid）、凍結は線形の試験のみ
    "複数の種類を付ける": {
        "task": "classification",
        "head": "linear_sigmoid",
        "freeze": "linear_probe",
    },
    # 物の塗り分け（軽い）: DINOv2 + 軽いヘッド、凍結は線形の試験のみ
    "物の塗り分け（軽い）": {
        "task": "segmentation",
        "head": "light",
        "freeze": "linear_probe",
    },
    # 指で指定して切り出す: SAM 2、凍結（指定だけ使う）
    "指で指定して切り出す": {
        "task": "segmentation",
        "head": "sam2",
        "freeze": "all",
    },
    # 決まった種類の塗り分け（高精度）: Mask2Former、LoRA で一部だけ学習する
    "決まった種類の塗り分け（高精度）": {
        "task": "segmentation",
        "head": "mask2former",
        "freeze": "lora",
    },
}

# 上級者が上書きしてよい欄の一覧。表の任意の欄のうち、この実装で扱う学習設定の欄。
_OVERRIDABLE_KEYS = ("task", "head", "freeze")


# {"責務":{"vision_preset_names":"既知の既定プリセット名を表の順で返す"},
#  "処理":["表のキーを順に取り出す","新しいリストにして返す（呼び出し側の変更が表へ及ばないようにする）"],
#  "引数":{},
#  "戻り値":{"names":"既定プリセット名のリスト（5 件）"},
#  "副作用":"なし。表は変更しない",
#  "エラー":"なし"}
def vision_preset_names():
    # 表の順序を保ったまま、新しいリストとして返す
    return list(_PRESETS.keys())


# {"責務":{"vision_preset":"既定プリセット名から task・head・freeze の学習設定の辞書を作る"},
#  "処理":["名前が文字列で既知か確かめる（未知は拒否する）","表の行を複製する","上書きがあれば許された欄だけ反映する","許されない欄の上書きは拒否する"],
#  "引数":{"name":"既定プリセット名（表の 5 件のいずれか）","overrides":"上級者の上書き（任意。task・head・freeze の欄だけ指定できる辞書）"},
#  "戻り値":{"config":"task・head・freeze の 3 欄を持つ新しい辞書（呼び出しごとに別の辞書）"},
#  "副作用":"なし。表は変更しない",
#  "エラー":"名前が既知でない、文字列でない時は ValueError。上書きに許されない欄がある時も ValueError"}
def vision_preset(name, overrides=None):
    # 名前は表のキーの完全一致だけを受け付ける（推測で近い名前に寄せない）
    if not isinstance(name, str) or name not in _PRESETS:
        raise ValueError("未知のプリセット名です: {!r}".format(name))

    # 表の行を複製し、呼び出し側が辞書を変えても表が変わらないようにする
    config = copy.deepcopy(_PRESETS[name])

    if overrides is None:
        return config

    # 上書きは許された欄だけを受け付け、知らない欄は黙って捨てずに拒否する
    for key, value in overrides.items():
        if key not in _OVERRIDABLE_KEYS:
            raise ValueError("上書きできない欄です: {!r}".format(key))
        config[key] = value
    return config
