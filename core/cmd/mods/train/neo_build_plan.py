# Neo の実行計画を組み立てる純粋な関数。層構成の検査と層の配置を 1 つの結果にまとめる。ファイル I/O・ネットワークは使わない。標準ライブラリと同じフォルダの neo_composition_check・neo_layer_placement のみ。
# 判断: tier は cpu_only・gpu_low・gpu_mid・gpu_high の 4 種だけを受け付け、それ以外は ValueError にする
# 判断: tier は結果に写すだけで、配置の計算には使わない（配置は vram_bytes と ram_bytes の値で決める）
# 判断: 層構成に問題がある時は配置を計算せず、placement を None にする
# 判断: 層の数（layers の文字の数）と layer_bytes の長さが違う時も、問題として報告し placement を None にする
# 判断: 層構成の問題と層の数の問題は、両方あれば両方とも problems に入れる（途中で止めない）
# 判断: use_order の不正や量の不正は問題として扱わず、place_layers が出す ValueError・TypeError をそのまま上へ送る

from __future__ import annotations

from neo_composition_check import check_composition
from neo_layer_placement import place_layers

ALLOWED_TIERS = ("cpu_only", "gpu_low", "gpu_mid", "gpu_high")


# {"責務":{"_check_int":"整数の引数の型を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）"},
#  "補足":["容量の型を確かめるために使う"]}
def _check_int(name: str, value) -> None:
    # bool は int の一種だが、容量としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")


# {"責務":{"build_plan":"区分・層構成・容量・層の量から、実行計画の結果の辞書を組み立てる"},
#  "処理":["tier が 4 種のどれかか確かめ、違えば ValueError にする","tier と layers の型を確かめ、容量の型を確かめる","check_composition で層構成を検査し、問題を集める","層構成の文字数の合計と layer_bytes の長さを比べ、違えば問題を入れる","問題が無ければ place_layers で配置を計算し、ok を True にする"],
#  "引数":{"tier":"実行の区分（cpu_only・gpu_low・gpu_mid・gpu_high のどれか）","layers":"空白区切りの層構成文字列","vram_bytes":"VRAM の容量（バイト）","ram_bytes":"RAM の容量（バイト）","layer_bytes":"層ごとの量（バイト）の配列","use_order":"層の添字を使う順に並べた配列"},
#  "戻り値":{"ok":"問題が無い時 True","problems":"見つかった問題の説明文の配列（見つかった順）","tier":"引数の区分をそのまま写したもの","layers":"引数の層構成をそのまま写したもの","placement":"place_layers の結果（vram・ram・storage）。問題がある時は None"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"tier が 4 種のどれでもない時、または place_layers が不正と判断した時","TypeError":"tier・layers が文字列でない時、容量が int でない時、または layer_bytes・use_order が配列でない時"},
#  "補足":["層の数は layers の各語の文字数の合計で数える","問題の文言は日本語で書く"]}
def build_plan(tier: str, layers: str, vram_bytes: int, ram_bytes: int, layer_bytes: list[int], use_order: list[int]) -> dict:
    # 区分を確かめる（型違いは TypeError、4 種以外は ValueError）
    if not isinstance(tier, str):
        raise TypeError("tier は文字列で指定してください")
    if tier not in ALLOWED_TIERS:
        raise ValueError("tier は cpu_only・gpu_low・gpu_mid・gpu_high のいずれかで指定してください")

    # 容量の型を確かめる
    _check_int("vram_bytes", vram_bytes)
    _check_int("ram_bytes", ram_bytes)

    # 層構成を検査する（型違いは check_composition が TypeError にする）
    composition = check_composition(layers)
    problems = list(composition["problems"])

    # 層の数を、層構成の各語の文字数の合計で数える
    layer_count = sum(len(word) for word in layers.split())
    if layer_count != len(layer_bytes):
        problems.append(
            "層の数 " + str(layer_count) + " と layer_bytes の数 " + str(len(layer_bytes)) + " が違います"
        )

    # 問題が 1 件でもあれば配置は計算しない
    if problems:
        return {"ok": False, "problems": problems, "tier": tier, "layers": layers, "placement": None}

    # 問題が無ければ配置を計算する
    placement = place_layers(layer_bytes, vram_bytes, ram_bytes, use_order)
    return {"ok": True, "problems": [], "tier": tier, "layers": layers, "placement": placement}
