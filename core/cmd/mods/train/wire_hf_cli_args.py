# Hugging Face 取得の CLI 引数の読み取り（hf_cli_args.parse_args）を、params の dict で呼べるようにする薄い層（通信・ファイルの読み書きはしない）。
import dataclasses

import hf_cli_args

OP_NAME = "utility_hf_cli_args_op"
# 必須のキーと、その値に求める型
_REQUIRED_KEYS = {"argv": list, "environ": dict}


# {"責務":{"_to_jsonable":"parse_args の結果を JSON にできる形（dict）へ変換する"},
#  "処理":["dataclass なら dataclasses.asdict で dict にする","dict ならそのまま返す","それ以外は vars() で dict にする"],
#  "引数":{"value":"parse_args の戻り値（dict・dataclass・独自型のいずれか）"},
#  "戻り値":{"result":"JSON にできる形の dict"},
#  "副作用":{"対象":"なし"},
#  "エラー":"なし（vars() で dict にできない型は TypeError になる）",
#  "補足":["戻り値の dict は新しく作るので、元のオブジェクトは変更しない"]}
def _to_jsonable(value):
    # dataclass は asdict で入れ子ごと dict にする
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return dataclasses.asdict(value)
    # 既に dict なら、コピーして返す
    if isinstance(value, dict):
        return dict(value)
    # それ以外の独自型は属性を dict にする
    return dict(vars(value))


# {"責務":{"run":"params から argv と environ を取り出し、hf_cli_args.parse_args の結果を {\"args\": 結果} として返す"},
#  "処理":["params が dict か確かめる","必須キー argv・environ があるか確かめる","各キーの型を確かめる",
#          "parse_args(argv, environ) を呼ぶ","結果を JSON にできる形に変換して {\"args\": 結果} で返す"],
#  "引数":{"params":"argv（list[str]）と environ（dict）を持つ dict。params 自体は変更しない"},
#  "戻り値":{"result":"{\"args\": 結果} の dict。結果は repo・revision・out_dir・token_set を持つ dict"},
#  "副作用":{"対象":"なし（params と environ を読むだけ）"},
#  "エラー":{"TypeError":"params が dict でない",
#           "ValueError":"必要なキーがない、型が違う、または parse_args が引数の誤りを検出した"},
#  "補足":["トークンの値は parse_args の戻り値に含まれない（有無だけ token_set で返す）"]}
def run(params: dict) -> dict:
    # 入力は dict でなければキーを読めない
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    # 必須キーが欠けている、または型が違う時は値を出さずに拒否する
    for key, expected in _REQUIRED_KEYS.items():
        if key not in params:
            raise ValueError(f"params に必要なキーがありません: {key}")
        if not isinstance(params[key], expected):
            raise ValueError(f"params[{key!r}] の型が不正です")
    # 引数の検査は parse_args に任せる（params は読むだけ）
    parsed = hf_cli_args.parse_args(params["argv"], params["environ"])
    return {"args": _to_jsonable(parsed)}
