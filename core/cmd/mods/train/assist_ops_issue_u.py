# Issue #151 の階層メモリを学習画面の操作として包む薄い層
# 各操作は dict で受けて dict で返す。学習もファイルも通信もしない
import issue151_memory


# {"責務":"鍵の列を順に参照・格納して最終的な項目と各参照のレベルを dict で返す","処理":["params が dict でなければ TypeError にする","levels と keys の欠落を ValueError にする","keys が list で各要素が文字列か確かめる","鍵ごとに格納前の lookup を記録してから store する（tick は添字）"],"引数":{"params":"{\"levels\": 容量の整数リスト, \"keys\": 参照する文字列の鍵のリスト（添字が tick になる）}"},"戻り値":"{\"items\": 最終的な項目のリスト, \"lookups\": 各鍵を格納前に参照したレベル（無ければ None）のリスト}","エラー":"params が dict でなければ TypeError。欠落は ValueError（日本語）。keys の形式不正は TypeError・ValueError。値の不正は issue151_memory の例外をそのまま送出"}
def run_memory_run(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 階層と鍵の列が無ければ実行できない
    for name in ("levels", "keys"):
        if name not in params:
            raise ValueError(f"'{name}' がありません")
    keys = params["keys"]
    if not isinstance(keys, list):
        raise TypeError("keys は list にしてください")
    for index, key in enumerate(keys):
        if not isinstance(key, str):
            raise ValueError(f"keys[{index}] は文字列にしてください")
    mem = issue151_memory.new_memory(params["levels"])
    lookups = []
    # 鍵ごとに、格納より前の参照結果を記録してから格納する
    for tick, key in enumerate(keys):
        lookups.append(issue151_memory.lookup(mem, key))
        mem = issue151_memory.store(mem, key, tick)
    return {"items": [dict(item) for item in mem["items"]], "lookups": lookups}


# {"責務":"命中数と参照数から命中率を求め、rate を dict で返す","処理":["params が dict でなければ TypeError にする","hits と lookups の欠落を ValueError にする","issue151_memory.hit_rate で丸めた命中率を求める"],"引数":{"params":"{\"hits\": 命中数の整数, \"lookups\": 参照数の整数（1 以上）}"},"戻り値":"{\"rate\": 小数第4位までの命中率の float}","エラー":"params が dict でなければ TypeError。欠落は ValueError（日本語）。値の不正は hit_rate の例外をそのまま送出"}
def run_hit_rate(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 命中数と参照数の両方が要る
    for name in ("hits", "lookups"):
        if name not in params:
            raise ValueError(f"'{name}' がありません")
    return {"rate": issue151_memory.hit_rate(params["hits"], params["lookups"])}


# 操作名から実行関数への対応表。学習画面はこの表から操作を選ぶ
OPS = {"utility_memory_run": run_memory_run, "utility_hit_rate": run_hit_rate}
