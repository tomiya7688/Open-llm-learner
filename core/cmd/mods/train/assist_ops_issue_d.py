# 既存の純粋な 3 モジュール（三値量子化・HDC/VSA・シフト重み）を学習画面の操作として包む薄い層
# 各操作は dict で受けて dict で返す。学習もファイルも通信もしない
import ternary_quant
import hdc_vsa
import shift_weights


# {"責務":"重みを三値に量子化し、量子化の誤差を dict で返す","処理":["params が dict でなければ TypeError にする","weights の欠落を ValueError にする","ternary_quant.quantize_ternary で量子化する","quantization_error で誤差を求める"],"引数":{"params":"{\"weights\": 実数のリスト}"},"戻り値":"{\"quantized\": {\"values\": 三値のリスト, \"scale\": スケール}, \"error\": 平均二乗誤差}","エラー":"params が dict でなければ TypeError。weights の欠落は ValueError（日本語）"}
def run_ternary(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    if "weights" not in params:
        raise ValueError("'weights' がありません")
    weights = params["weights"]
    # 量子化してから、その結果で誤差を求める
    quantized = ternary_quant.quantize_ternary(weights)
    return {
        "quantized": quantized,
        "error": ternary_quant.quantization_error(weights, quantized),
    }


# {"責務":"HDC/VSA の記録の作成、または最も近い記憶の検索を行い、結果を dict で返す","処理":["params が dict でなければ TypeError にする","mode の値を確かめる（record か cleanup）","record なら pairs・dim・seed、cleanup なら query・memory の欠落を確かめる","mode に応じて hdc_vsa の関数を呼ぶ"],"引数":{"params":"record の時は {\"mode\": \"record\", \"pairs\": [[役割, 充填子], ...], \"dim\": 次元, \"seed\": シード}、cleanup の時は {\"mode\": \"cleanup\", \"query\": 整数のリスト, \"memory\": {名前: ベクトル}}"},"戻り値":"record は {\"vector\": 記録のベクトル}、cleanup は {\"name\": 最も近い名前, \"score\": 類似度}","エラー":"params が dict でなければ TypeError。欠落や mode の誤りは ValueError（日本語）"}
def run_hdc(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    mode = params.get("mode")
    if mode == "record":
        for key in ("pairs", "dim", "seed"):
            if key not in params:
                raise ValueError(f"'{key}' がありません")
        return {"vector": hdc_vsa.make_record(params["pairs"], params["dim"], params["seed"])}
    if mode == "cleanup":
        for key in ("query", "memory"):
            if key not in params:
                raise ValueError(f"'{key}' がありません")
        name, score = hdc_vsa.cleanup(params["query"], params["memory"])
        return {"name": name, "score": score}
    raise ValueError("'mode' は \"record\" か \"cleanup\" で指定してください")


# {"責務":"シフト表現の重みで 1 行の行列とベクトルの積を求め、または演算数を数えて dict で返す","処理":["params が dict でなければ TypeError にする","count_rows があれば演算数の計算へ進み、count_cols の欠落を確かめる","そうでなければ weights と x の欠落を確かめる","重みを to_shift で変換して 1 行にし、shift_matvec で積を求める"],"引数":{"params":"積の時は {\"weights\": 実数のリスト, \"x\": 実数のリスト}、演算数の時は {\"count_rows\": 行数, \"count_cols\": 列数}"},"戻り値":"積の時は {\"y\": 結果のリスト}、演算数の時は {\"ops\": count_ops の結果}","エラー":"params が dict でなければ TypeError。欠落は ValueError（日本語）"}
def run_shift(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # count_rows があれば演算数の計算として扱う
    if "count_rows" in params:
        if "count_cols" not in params:
            raise ValueError("'count_cols' がありません")
        return {"ops": shift_weights.count_ops(params["count_rows"], params["count_cols"])}
    for key in ("weights", "x"):
        if key not in params:
            raise ValueError(f"'{key}' がありません")
    # 重みを 1 行の行列にしてベクトルと掛ける
    row = [shift_weights.to_shift(w) for w in params["weights"]]
    return {"y": shift_weights.shift_matvec([row], params["x"])}


# 受け付ける操作の辞書（trainer.OPS へ登録する）。関数の定義の後に置く
OPS = {
    "utility_ternary": run_ternary,
    "utility_hdc": run_hdc,
    "utility_shift": run_shift,
}
