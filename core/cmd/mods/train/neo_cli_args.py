# Neo のコマンド引数を argparse で読み取る関数。標準ライブラリのみ。ネットワークは使わない。
# 判断: 解析では与えられた引数だけを辞書に入れ、その辞書を neo_config_io.normalize に通して既定値を補う（戻り値は normalize の結果）
# 判断: 整数の引数（--cpu-count・--checkpoint-every・--max-checkpoints）は 1 以上とし、0 以下は ValueError にする
# 判断: 文字列の引数（--tier・--layers・--mode）の空文字列は ValueError にする
# 判断: neo_config_io.py が無い環境では既定値の補完を行わず、与えられた辞書をそのまま返す
# 判断: argparse の省略形（前方一致）は受け付けない

from __future__ import annotations

import argparse
import contextlib
import io

try:
    # 既定値を補う関数。無い環境では None のままにする
    from neo_config_io import normalize as _normalize
except ImportError:
    _normalize = None


# {"責務":{"_build_parser":"Neo の引数定義を持つ argparse の解析器を作る"},
#  "処理":["終了せず例外にする解析器を作る（省略形は受け付けない）","文字列の引数と整数の引数を登録する","省略された引数は既定値を入れず、与えられたものだけを残す"],
#  "引数":{},
#  "戻り値":{"parser":"Neo の引数定義を持つ argparse.ArgumentParser"},
#  "副作用":"なし",
#  "エラー":{},
#  "補足":["既定値は設定されず、normalize が補う"]}
def _build_parser() -> argparse.ArgumentParser:
    # 省略形を許すと意図しない引数を受けるので、無効にする
    parser = argparse.ArgumentParser(prog="neo", allow_abbrev=False)
    # 文字列の引数。既定値は入れず、与えられた時だけ残す
    parser.add_argument("--tier", default=argparse.SUPPRESS)
    parser.add_argument("--layers", default=argparse.SUPPRESS)
    parser.add_argument("--mode", default=argparse.SUPPRESS)
    # 整数の引数
    parser.add_argument("--cpu-count", type=int, default=argparse.SUPPRESS)
    parser.add_argument("--checkpoint-every", type=int, default=argparse.SUPPRESS)
    parser.add_argument("--max-checkpoints", type=int, default=argparse.SUPPRESS)
    return parser


# {"責務":{"parse":"コマンド引数を読み、与えられたものだけを辞書にして既定値を補う"},
#  "処理":["argv が list[str] か確かめ、違えば TypeError にする","argparse で解析し、終了させる場合は SystemExit を ValueError に変換する","整数の引数が 1 以上か、文字列の引数が空でないかを確かめる","neo_config_io.normalize が使える時は、それを通して既定値を補う"],
#  "引数":{"argv":"コマンド引数の文字列のリスト（プログラム名は含まない）"},
#  "戻り値":{"config":"与えられた引数の辞書。normalize が使える時は既定値を補った辞書"},
#  "副作用":"なし（標準エラーへの出力は抑える）",
#  "エラー":{"TypeError":"argv が list[str] でない時","ValueError":"未知の引数・値の欠落・整数でない値・範囲外の値など、不正な引数の時（argparse が終了させる場合を含む）"},
#  "補足":["normalize が無い環境では、戻り値は与えられた引数だけの辞書になる"]}
def parse(argv: list[str]) -> dict:
    # 型を確かめる（list[str] 以外は TypeError）
    if not isinstance(argv, list) or not all(isinstance(item, str) for item in argv):
        raise TypeError("argv は文字列のリストで指定してください")

    parser = _build_parser()
    # argparse はエラー時に終了するので、SystemExit を捕まえて ValueError にする
    # 標準エラーへの使い方の表示は抑える
    sink = io.StringIO()
    try:
        with contextlib.redirect_stderr(sink):
            namespace = parser.parse_args(argv)
    except SystemExit:
        raise ValueError("引数が不正です: " + " ".join(argv))

    # 与えられた引数だけを辞書にする
    config = dict(vars(namespace))

    # 文字列の引数は空でないことを確かめる
    for key in ("tier", "layers", "mode"):
        if key in config and config[key] == "":
            raise ValueError("--" + key + " は空にできません")
    # 整数の引数は 1 以上であることを確かめる
    for key in ("cpu_count", "checkpoint_every", "max_checkpoints"):
        if key in config and config[key] < 1:
            raise ValueError("--" + key.replace("_", "-") + " は 1 以上で指定してください")

    # 既定値の補完は neo_config_io.normalize に任せる（無ければそのまま返す）
    if _normalize is not None:
        return _normalize(config)
    return config
