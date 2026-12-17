# Neo のコマンド引数を読み、計画を実行する関数の入口。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 計画に必要な入力（layer_bytes・vram_bytes・ram_bytes・use_sequence・vram_slots・windows・step_seconds）は、固定の試験用の既定値を使う。これは試験用の既定で、利用者の実測ではない
# 判断: 固定の既定値は layer_bytes [1000, 1000]、vram_bytes 10**9、ram_bytes 10**9、use_sequence [0, 1, 0]、vram_slots 1、windows [(0, 0, 23, 59)]、step_seconds 1.0 とする
# 判断: neo_plan_pipeline.run_plan は遅延 import する。モジュールが無い環境では、呼び出し時に ImportError になる（この入口では作らない）
# 判断: 引数の解析は neo_cli_args.parse に任せ、既定値の補完は neo_config_io.normalize に任せる

from __future__ import annotations

from neo_cli_args import parse


# {"責務":{"_plan_inputs":"計画に渡す固定の試験用の入力を、呼び出しごとに新しく作る"},
#  "処理":["layer_bytes・use_sequence・windows は新しいリストにする","数値の入力を固定の既定値で入れる"],
#  "引数":{},
#  "戻り値":{"inputs":"run_plan の数値・配列の引数を入れた辞書"},
#  "副作用":"なし",
#  "エラー":{},
#  "補足":["試験用の既定値であり、利用者の実測値ではない"]}
def _plan_inputs() -> dict:
    return {
        "layer_bytes": [1000, 1000],
        "vram_bytes": 10**9,
        "ram_bytes": 10**9,
        "use_sequence": [0, 1, 0],
        "vram_slots": 1,
        "windows": [(0, 0, 23, 59)],
        "step_seconds": 1.0,
    }


# {"責務":{"run_from_args":"コマンド引数から設定を作り、固定の試験用の入力と合わせて計画を実行する"},
#  "処理":["argv が文字列のリストか確かめ、違えば TypeError にする","neo_cli_args.parse で設定を得る（既定値を含む）","固定の試験用の入力を作る","neo_plan_pipeline.run_plan を設定と入力で呼び、その戻り値を返す"],
#  "引数":{"argv":"コマンド引数の文字列のリスト（プログラム名は含まない）"},
#  "戻り値":"neo_plan_pipeline.run_plan の戻り値",
#  "副作用":"run_plan の副作用に従う（この関数自身はファイルや通信をしない）",
#  "エラー":{"TypeError":"argv が文字列のリストでない時","ValueError":"neo_cli_args.parse が不正と判断した時","ImportError":"neo_plan_pipeline が無い時"},
#  "補足":["argv が空なら、既定値だけの設定で実行する"]}
def run_from_args(argv: list[str]) -> dict:
    # 型は parse でも確かめるが、ここでも先に確かめて入口の契約を明確にする
    if not isinstance(argv, list) or not all(isinstance(item, str) for item in argv):
        raise TypeError("argv は文字列のリストで指定してください")

    config = parse(argv)
    inputs = _plan_inputs()

    # 計画の実行は遅延 import で行う（無ければ ImportError）
    from neo_plan_pipeline import run_plan

    return run_plan(
        config=config,
        layer_bytes=inputs["layer_bytes"],
        vram_bytes=inputs["vram_bytes"],
        ram_bytes=inputs["ram_bytes"],
        use_sequence=inputs["use_sequence"],
        vram_slots=inputs["vram_slots"],
        windows=inputs["windows"],
        step_seconds=inputs["step_seconds"],
    )
