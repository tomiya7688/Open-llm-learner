"""Issue #144 の構造空間ユーティリティを、アシスト操作として呼び出せるようにする窓口。

OPS の値は params 辞書を受け取り、結果の辞書を返す関数である。
"""

from issue144_space import count_space, mix_ratio, validate_block


# {"責務":"必要なキーが params に揃っているか確認する","処理":["params が辞書かを確認する","不足しているキーを集める","不足があれば日本語のメッセージで ValueError を送出する"],"引数":{"params":"操作への入力辞書","keys":"必須キーのタプル"},"戻り値":"なし","エラー":"params が辞書でない場合は TypeError、キーが不足する場合は ValueError を送出する"}
def _require_keys(params, keys):
    # 呼び出し側の型ミスを早く見つけるため、辞書かどうかを先に確かめる
    if not isinstance(params, dict):
        raise TypeError("params は辞書である必要があります")
    # 不足したキーを全部まとめて示し、利用者が一度で直せるようにする
    missing = [key for key in keys if key not in params]
    if missing:
        raise ValueError(f"必須キーが不足しています: {', '.join(missing)}")


# {"責務":"種別・深さ・幅から構造の総数を返す アシスト操作","処理":["kinds, depth, widths が揃っているか確認する","count_space で総数を求める","結果を count キーの辞書で返す"],"引数":{"params":"kinds, depth, widths を含む辞書"},"戻り値":"{\"count\": 総数} の辞書","エラー":"params が辞書でない場合は TypeError、キー不足や不正値の場合は ValueError を送出する"}
def run_space_count(params):
    # 必須キーの有無を確かめてから計算に渡す
    _require_keys(params, ("kinds", "depth", "widths"))
    total = count_space(params["kinds"], params["depth"], params["widths"])
    return {"count": total}


# {"責務":"アーキテクチャの種別ごとの混合比を返す アシスト操作","処理":["architecture キーがあるか確認する","各ブロックを validate_block で検証する","mix_ratio で種別ごとの件数を求める","結果を mix キーの辞書で返す"],"引数":{"params":"architecture を含む辞書（ブロック辞書のリスト）"},"戻り値":"{\"mix\": 種別ごとの件数の辞書} の辞書","エラー":"params が辞書でない場合は TypeError、キー不足・空・不正ブロックの場合は ValueError を送出する"}
def run_space_mix(params):
    # 必須キーの有無を確かめる
    _require_keys(params, ("architecture",))
    architecture = params["architecture"]
    # architecture は走査できる list であることを求める
    if not isinstance(architecture, list):
        raise TypeError("architecture は list である必要があります")
    # 各ブロックを先に検証し、不正な入力を計算前に弾く
    for block in architecture:
        validate_block(block)
    return {"mix": mix_ratio(architecture)}


# 操作名から実行関数への対応表。アシスト基盤はこの辞書だけを参照する。
OPS = {
    "utility_space_count": run_space_count,
    "utility_space_mix": run_space_mix,
}
