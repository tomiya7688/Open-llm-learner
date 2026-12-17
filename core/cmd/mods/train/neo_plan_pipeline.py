# Neo の実行計画を、設定の正規化から配置・追い出し・実行枠・歩数の見積もりまでまとめて組み立てる純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリと同じフォルダの neo_* 部品のみ。
# 判断: 使用順（use_sequence）・枠の数（vram_slots）・実行枠（windows）・秒数（step_seconds）は、計画の ok に関係なく必ず下位の関数で検査する。不正なら ok が True・False のどちらでも例外にする
# 判断: 層の使用順（use_order）は、層の添字 0 から順に並べた配列とする（引数では受け取らない）
# 判断: ok が False の時は placement 以外の offload・windows・budget を None にする。placement は build_plan の結果（None）をそのまま入れる
# 判断: 戻り値の config は neo_config_io.normalize の結果（既定値を補った新しい辞書）とする
# 判断: layer_bytes は配列であることだけを確かめ、要素の検査は place_layers に任せる（ok が True の時だけ検査される）

from __future__ import annotations

from neo_build_plan import build_plan
from neo_config_io import normalize
from neo_offload_schedule import offload_schedule
from neo_run_window_plan import run_windows
from neo_window_budget import window_budget


# {"責務":{"run_plan":"設定と資源量から、配置・追い出しの列・実行枠・歩数の見積もりをまとめた計画の辞書を返す"},
#  "処理":["neo_config_io.normalize で設定を正規化する","layer_bytes が配列か確かめる","層の使用順を 0 から順に並べる","build_plan で層構成と配置を検査する","使用順・枠の数・実行枠・秒数を offload_schedule・run_windows・window_budget で検査し、結果を求める","ok が False なら offload・windows・budget を None にして返す","ok が True なら配置と各結果を入れて返す"],
#  "引数":{"config":"Neo の設定の辞書（neo_config_io.normalize が受け付ける鍵だけ）","layer_bytes":"層ごとの量（バイト）の配列","vram_bytes":"VRAM の容量（バイト）","ram_bytes":"RAM の容量（バイト）","use_sequence":"層の番号を使う順に並べた配列","vram_slots":"VRAM の枠の数（1 以上）","windows":"実行できる時間帯の配列。各要素は（開始時, 開始分, 終了時, 終了分）の tuple","step_seconds":"1 回の step の秒数（0 より大きい有限の数）"},
#  "戻り値":{"config":"正規化した設定の辞書","ok":"計画が成り立つ時 True","problems":"見つかった問題の説明文の配列","placement":"VRAM・RAM・ストレージに置く層の添字の辞書。ok が False の時は None","offload":"追い出しと読み込みの列（ok が True の時のみ。それ以外は None）","windows":"各時間帯の開始・終了の分・0 時をまたぐか・長さ（ok が True の時のみ）","budget":"合計分と歩数の見積もり（ok が True の時のみ）"},
#  "副作用":"なし（引数の config と配列は変えない）",
#  "エラー":{"TypeError":"config が辞書でない時、層の量・使用順・時間帯の配列が配列でない時、または容量・枠の数・秒数の型が違う時","ValueError":"設定の鍵や値が不正な時、tier が 4 種以外の時、枠の数や秒数が範囲外の時、時間帯の値が範囲外の時"},
#  "補足":["空の使用順・空の時間帯は、それぞれ空の配列と歩数 0 になる","層構成が問題の時は、問題の説明文だけが返る"]}
def run_plan(config: dict, layer_bytes: list[int], vram_bytes: int, ram_bytes: int, use_sequence: list[int], vram_slots: int, windows: list[tuple[int, int, int, int]], step_seconds: float) -> dict:
    # 設定を正規化する（型違いは TypeError、許さない鍵や範囲外は ValueError）
    normalized = normalize(config)

    # 層の量の一覧は配列で受け取る
    if not isinstance(layer_bytes, list):
        raise TypeError("layer_bytes は配列で指定してください")

    # 層の使用順は 0 から順に並べた配列にする
    use_order = list(range(len(layer_bytes)))

    # 層構成と配置を検査する（tier の不正は build_plan が ValueError にする）
    planned = build_plan(normalized["tier"], normalized["layers"], vram_bytes, ram_bytes, layer_bytes, use_order)

    # 使用順・枠の数・実行枠・秒数は、ok に関係なく同じ規則で検査する
    schedule = offload_schedule(use_sequence, vram_slots)
    runs = run_windows(windows)
    budget = window_budget(runs, step_seconds)

    # 問題があれば配置だけを返し、他の結果は None にする
    if not planned["ok"]:
        return {
            "config": normalized,
            "ok": False,
            "problems": planned["problems"],
            "placement": planned["placement"],
            "offload": None,
            "windows": None,
            "budget": None,
        }

    # 問題が無ければ、すべての結果をそろえて返す
    return {
        "config": normalized,
        "ok": True,
        "problems": [],
        "placement": planned["placement"],
        "offload": schedule,
        "windows": runs,
        "budget": budget,
    }
