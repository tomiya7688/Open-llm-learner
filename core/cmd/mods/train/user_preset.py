# 利用者の Preset の保存と読み込み（N202）。調整後の設定を store_dir 配下の JSON ファイルとして扱う。
# {"責務":{"module":"利用者の Preset を名前付きの JSON で保存・読込する。名前は安全な文字だけに限り、パス操作を防ぐ"}}
import json
import os
import re


# 名前の許可パターン。英数字・アンダースコア・ハイフンの 1〜40 文字（区切りや ".." を含まない）
PRESET_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_\-]{1,40}$")


# {"責務":"Preset 名が許可パターンに合うかを確かめ、合わなければ ValueError にする。","処理":["名前が文字列かを確かめる","PRESET_NAME_PATTERN に全体が一致するかを確かめる"],"引数":{"name":"検査する Preset 名"},"戻り値":{"name":"検査を通った同じ名前（str）"},"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"名前が文字列でない、または許可パターンに合わない時（../x などのパス操作も含む）"}}
def _check_name(name: str) -> str:
    # 文字列以外は名前として扱わない
    if not isinstance(name, str):
        raise ValueError("Preset 名は文字列で指定してください")
    # 改行を含む末尾の差を防ぐため fullmatch を使う
    if not PRESET_NAME_PATTERN.fullmatch(name):
        raise ValueError(
            "Preset 名は英数字・アンダースコア・ハイフンの 1〜40 文字で指定してください"
        )
    return name


# {"責務":"利用者の Preset を store_dir 配下の <name>.json として保存し、保存先のパスを返す。","処理":["名前を検査する","config が dict か確かめる","store_dir が無ければ作る","JSON として書き出す（既存のファイルは上書きする）"],"引数":{"store_dir":"保存先のディレクトリ","name":"Preset 名（許可パターンに合うもの）","config":"保存する設定の dict（JSON にできる値のみ）"},"戻り値":{"path":"保存したファイルのパス（str）"},"副作用":{"ファイル":"store_dir に <name>.json を作成または上書きする"},"エラー":{"ValueError":"名前が不正、または config が dict でない時"}}
def save_preset(store_dir: str, name: str, config: dict) -> str:
    _check_name(name)
    if not isinstance(config, dict):
        raise ValueError("保存する設定は dict で指定してください")

    # 保存先が無ければ作る
    os.makedirs(store_dir, exist_ok=True)
    path = os.path.join(store_dir, f"{name}.json")
    # 日本語を含む値もそのまま読めるように UTF-8 で書く
    with open(path, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2, sort_keys=True)
    return path


# {"責務":"store_dir 配下の <name>.json を読み、保存された設定の dict を返す。","処理":["名前を検査する","対応するファイルを UTF-8 の JSON として読む","読んだ値が dict か確かめる"],"引数":{"store_dir":"保存先のディレクトリ","name":"Preset 名（許可パターンに合うもの）"},"戻り値":{"config":"保存されていた設定の dict"},"副作用":{"ファイル":"読み取りのみ"},"エラー":{"ValueError":"名前が不正な時、または保存内容が dict でない時","FileNotFoundError":"指定の名前の Preset が無い時（日本語メッセージ）"}}
def load_preset(store_dir: str, name: str) -> dict:
    _check_name(name)
    path = os.path.join(store_dir, f"{name}.json")
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Preset が見つかりません: {name}")

    with open(path, encoding="utf-8") as f:
        config = json.load(f)
    if not isinstance(config, dict):
        raise ValueError("保存された Preset の内容が dict ではありません")
    return config
