OP_NAME = "utility_bench_record_op"

from bench_record import make_record

# 必要なキーの一覧（make_record の引数と同じ名前）
REQUIRED_KEYS = (
    "name",
    "arch",
    "bpb",
    "task_acc",
    "ram_gb",
    "vram_gb",
    "tokens_per_sec",
    "watt",
    "seed",
)


# {"責務":{"run":"params の値を make_record に渡し、小型モデル比較の 1 件分の記録を返す"},
#  "処理":["params が dict か確かめる","必要なキーが全て揃っているか確かめる","params の値で make_record を呼ぶ","make_record の結果をそのまま返す"],
#  "引数":{"params":"make_record の引数名をキーに持つ dict。値は make_record の仕様に従う"},
#  "戻り値":{"record":"make_record が返す辞書（name・arch・bpb・task_acc・ram_gb・vram_gb・tokens_per_sec・watt・seed を持つ）"},
#  "副作用":"なし。params は変更しない",
#  "エラー":"params が dict でない時は TypeError。必要なキーが欠けている時は ValueError。値の検査で失敗した時は make_record の ValueError をそのまま送出する",
#  "補足":"キーが存在すれば値が None でも受け付ける。値の範囲検査は make_record に任せる"}
def run(params: dict) -> dict:
    # 引数が dict でなければ、キーを引けないので拒否する
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 欠けているキーを一覧にして、まとめて通知する
    missing = [key for key in REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"params に必要なキーがありません: {', '.join(missing)}")

    # 値は取り出すだけで params 自体は書き換えない
    return make_record(**{key: params[key] for key in REQUIRED_KEYS})
