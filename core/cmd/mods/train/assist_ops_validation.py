# 学習の分厚い検証の報告を返す操作（utility_validation_report_op）。deep_validation の純粋関数を、操作の規格（dict で受けて dict で返す）に包む薄い層
# 「records」（予測・正解・入力の列）と「reference_inputs」（ずれの比較に使う参照の入力の列）を受け、検証の報告を返す。学習もファイルも通信もしない
# {"責務":{"module":"deep_validation の検証報告（build_validation_report）を、操作の規格に合わせて呼ぶ","処理":["params が dict でなければ TypeError にする","records と reference_inputs を取り出す","build_validation_report に渡して報告を返す"],"引数":{"params":"records（list）と reference_inputs（list）を持つ dict"},"戻り値":{"型":"dict","内容":"build_validation_report の報告"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"中身が不正な時（deep_validation が投げる）"}},"補足":"学習の結果欄に出す検証報告の入口。画面の表示は gui/learn/validation_report_view.js が担う"}
import deep_validation

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_validation_report_op"

# 受け付ける操作の辞書（trainer.OPS へ登録する）
OPS = {}


# {"責務":"検証報告の操作を実行し、報告を dict で返す","処理":["params が dict でなければ TypeError にする","records と reference_inputs を取り出す（省略時は空の列）","deep_validation.build_validation_report に渡して報告を返す"],"引数":{"params":"records と reference_inputs を持つ dict"},"戻り値":{"型":"dict","内容":"検証の報告"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"中身が不正な時（deep_validation が投げる）"}}
def run_validation_report(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない（呼び出し側の型の誤りを早く知らせるため）
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 省略された列は空として扱う（空の検証は deep_validation が扱う）
    records = params.get("records", [])
    reference_inputs = params.get("reference_inputs", [])
    return deep_validation.build_validation_report(records, reference_inputs)


OPS[OP_NAME] = run_validation_report
