# 既存の純粋な計算 4 件（馬の体重換算・仕訳の貸借一致・警備の交代・見守りの訪問予定）を学習画面の操作として包む薄い層
# 各操作は dict で受けて dict で返す。学習もファイルも通信もしない
import horse_weight_convert
import journal_balance
import guard_shift
import visit_schedule



# {"責務":"馬の体重を単位換算し、結果を dict で返す","処理":["params が dict でなければ TypeError にする","value・from・to の欠落を ValueError にする","horse_weight_convert.convert で換算する"],"引数":{"params":"{\"value\": 値, \"from\": 元の単位, \"to\": 換算先の単位}"},"戻り値":"{\"result\": 換算後の値（文字列）}","エラー":"params が dict でなければ TypeError。キーの欠落は ValueError（日本語）"}
def run_horse_weight(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 必要な鍵が揃っているか確かめる
    for key in ("value", "from", "to"):
        if key not in params:
            raise ValueError(f"'{key}' がありません")
    return {"result": horse_weight_convert.convert(params["value"], params["from"], params["to"])}


# {"責務":"仕訳の行の借方と貸方が一致するか判定し、結果を dict で返す","処理":["params が dict でなければ TypeError にする","lines の欠落を ValueError にする","journal_balance.check_balance で判定する"],"引数":{"params":"{\"lines\": [{\"side\": \"debit\" または \"credit\", \"amount\": 金額}, ...]}"},"戻り値":"{\"result\": 合計と一致の判定の dict}","エラー":"params が dict でなければ TypeError。lines の欠落は ValueError（日本語）"}
def run_journal_balance(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 仕訳の行の列が無ければ判定できない
    if "lines" not in params:
        raise ValueError("'lines' がありません")
    return {"result": journal_balance.check_balance(params["lines"])}


# {"責務":"警備の勤務の計算（長さ・重なり）を行い、結果を dict で返す","処理":["params が dict でなければ TypeError にする","shifts の欠落と mode の値を確かめる","mode に応じて guard_shift の関数を呼ぶ"],"引数":{"params":"{\"shifts\": [{\"name\", \"start\", \"end\"}, ...], \"mode\": \"lengths\" または \"overlaps\"}"},"戻り値":"{\"result\": 勤務の長さの列、または重なりの組の列}","エラー":"params が dict でなければ TypeError。欠落や mode の誤りは ValueError（日本語）"}
def run_guard_shift(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    if "shifts" not in params:
        raise ValueError("'shifts' がありません")
    mode = params.get("mode")
    if mode == "lengths":
        return {"result": guard_shift.shift_lengths(params["shifts"])}
    if mode == "overlaps":
        return {"result": guard_shift.find_overlaps(params["shifts"])}
    raise ValueError("'mode' は \"lengths\" か \"overlaps\" で指定してください")


# {"責務":"見守りの訪問の予定を整理（並べ替え・重なり・空き時間）し、結果を dict で返す","処理":["params が dict でなければ TypeError にする","visits の欠落と mode の値を確かめる","mode に応じて visit_schedule の関数を呼ぶ"],"引数":{"params":"{\"visits\": [{\"name\", \"start\", \"end\"}, ...], \"mode\": \"arrange\" または \"conflicts\" または \"gaps\"}"},"戻り値":"{\"result\": 並べた訪問・重なりの組・空き時間のいずれか}","エラー":"params が dict でなければ TypeError。欠落や mode の誤りは ValueError（日本語）"}
def run_visit_schedule(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    if "visits" not in params:
        raise ValueError("'visits' がありません")
    mode = params.get("mode")
    if mode == "arrange":
        return {"result": visit_schedule.arrange_visits(params["visits"])}
    if mode == "conflicts":
        return {"result": visit_schedule.find_conflicts(params["visits"])}
    if mode == "gaps":
        return {"result": visit_schedule.gaps(params["visits"])}
    raise ValueError("'mode' は \"arrange\"・\"conflicts\"・\"gaps\" のいずれかで指定してください")


# 受け付ける操作の辞書（trainer.OPS へ登録する）。関数の定義の後に置く
OPS = {
    "utility_horse_weight": run_horse_weight,
    "utility_journal_balance": run_journal_balance,
    "utility_guard_shift": run_guard_shift,
    "utility_visit_schedule": run_visit_schedule,
}


