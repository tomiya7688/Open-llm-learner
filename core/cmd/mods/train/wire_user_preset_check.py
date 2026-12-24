# 利用者の Preset の保存・読込・一覧（user_preset）を、学習画面の操作の規格（params の dict を受けて dict を返す）に包む薄い層（N310）。
# {"責務":{"module":"user_preset の save_preset・load_preset を、action（save・load・list）で選べる一つの操作に包む"},
#  "処理":["params が dict か確かめる","action が save・load・list のどれかを確かめる","store_dir が空でない str か確かめる","action に応じて user_preset を呼び、結果を dict にする"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"save は store_dir に <name>.json を書く。load と list は読むだけ","通信":"なし"},
#  "エラー":{"TypeError":"params が dict でない時","ValueError":"action・name・config・store_dir が規格に合わない時、または存在しない Preset を読もうとした時"}}
import os
import re

import user_preset

# 利用者の Preset を置く固定の場所。呼び出し側からは場所を選ばせず、フォルダ名だけを受け付ける
_PRESET_ROOT = os.path.join(os.path.expanduser("~"), ".text-eater", "presets")
_DIR_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")


# {"責務":"保存先のフォルダ名を固定の場所の中のパスに変える","処理":["名前が英数字・_・.・- だけの 1〜64 文字か確かめる","'..' を含む名前を拒否する","固定の場所と結合して返す"],"引数":{"name":"保存先のフォルダ名（str）"},"戻り値":"固定の場所の中の絶対パス（str）","副作用":"なし","エラー":{"ValueError":"名前が規格に合わない時"},"補足":"パスの区切りや '..' を許すと、サーバーが書ける任意の場所に保存できてしまうため、名前だけに限る"}
def _preset_dir(name: str) -> str:
    if not _DIR_NAME_RE.match(name) or ".." in name:
        raise ValueError("store_dir は英数字・_・.・- だけの名前（1〜64 文字）にしてください")
    return os.path.join(_PRESET_ROOT, name)

# 操作の名前（学習画面が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_user_preset_op"

# 受け付ける action の一覧（この外の値は ValueError にする）
ACTIONS = ("save", "load", "list")

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params から必須の str を取り出し、空でないかを確かめる","処理":["キーが無い、または str でない時は ValueError にする","空の文字列も ValueError にする"],"引数":{"params":"読む dict","key":"取り出すキー名"},"戻り値":{"型":"str","内容":"取り出した文字列"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"キーが無い、str でない、または空の時"}}
def _require_str(params: dict, key: str) -> str:
    # 値が無い、または文字列でない時は規格違いとして扱う
    value = params.get(key)
    if not isinstance(value, str):
        raise ValueError(f"{key} は str で指定してください")
    # 空の文字列では保存先も Preset 名も決められないため拒否する
    if value == "":
        raise ValueError(f"{key} は空にできません")
    return value


# {"責務":"利用者の Preset の保存・読込・一覧を行い、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","action を確かめる","store_dir を確かめる","action に応じて save_preset・load_preset を呼ぶ、または store_dir 内の *.json の名前を並べる"],"引数":{"params":"action（save・load・list）・store_dir（str）・name（save と load で必要）・config（save で必要な dict）を持つ dict。省略可。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"save は ok・action・path、load は ok・action・name・config、list は ok・action・names（昇順の名前の list）"},"副作用":{"ファイル":"save のみ store_dir に <name>.json を作成または上書きする。load と list は読むだけ","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"規格に合わない時、または読もうとした Preset が無い時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # action は決まった三つだけを受け付ける
    action = params.get("action")
    if action not in ACTIONS:
        raise ValueError("action は save・load・list のいずれかにしてください")

    store_dir = _preset_dir(_require_str(params, "store_dir"))

    # 一覧は保存先の中身を見るだけなので、名前は要らない
    if action == "list":
        return _list_names(store_dir)

    # 保存と読込は Preset 名が要る。名前の形式の検査は user_preset が行う
    name = params.get("name")
    if not isinstance(name, str):
        raise ValueError("name は str で指定してください")

    if action == "save":
        config = params.get("config")
        if not isinstance(config, dict):
            raise ValueError("config は dict で指定してください")
        path = user_preset.save_preset(store_dir, name, config)
        return {"ok": True, "action": "save", "path": path}

    # load: 存在しない名前は学習画面に表示できるよう ValueError にする
    try:
        config = user_preset.load_preset(store_dir, name)
    except FileNotFoundError as error:
        raise ValueError(str(error)) from error
    return {"ok": True, "action": "load", "name": name, "config": config}


# {"責務":"store_dir 直下の *.json の名前（拡張子を除く）を昇順の list にする","処理":["store_dir が無ければ空の list を返す","*.json の通常ファイルだけを数える","拡張子を除いた名前を昇順に並べる"],"引数":{"store_dir":"一覧を取るディレクトリ"},"戻り値":{"型":"dict","内容":"ok・action（list）・names（名前の list）"},"副作用":{"ファイル":"読むだけ","通信":"なし"},"エラー":{"なし":"例外は投げない"}}
def _list_names(store_dir: str) -> dict:
    # 保存先がまだ無い時は Preset が無いものとして扱う
    if not os.path.isdir(store_dir):
        return {"ok": True, "action": "list", "names": []}

    names = []
    for entry in os.listdir(store_dir):
        path = os.path.join(store_dir, entry)
        # 通常ファイルの .json だけを Preset とみなす
        if entry.endswith(".json") and os.path.isfile(path):
            names.append(entry[: -len(".json")])
    return {"ok": True, "action": "list", "names": sorted(names)}
