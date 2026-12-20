# 資源計画の要約を日本語 1 段落にする（R08・#158）。区分・プリセット・契約の問題数を文章にまとめる。
# 外部への通信・ファイルの読み書き・時刻の取得は行わない（同じ入力なら同じ出力になるようにする）。
# {"責務":{"module":"区分・プリセット・契約の問題の一覧から資源計画の要約文を作る"},
#  "処理":["_ALLOWED_TIERS: 受け付ける区分の一覧を持つ","summarize_resource_plan: 引数を検査し、問題数に応じた日本語の段落を返す"],
#  "補足":"区分は storage_only, cpu_only, low_ram, gaming, workstation のみ受け付ける。"}

# 受け付ける区分の一覧。これ以外の文字列は ValueError にする
_ALLOWED_TIERS = ("storage_only", "cpu_only", "low_ram", "gaming", "workstation")


# {"責務":{"summarize_resource_plan":"区分・プリセット・契約の問題の一覧から日本語 1 段落の要約を作る"},
#  "処理":["tier の型と値を検査する","preset の型と空文字を検査する","contract_problems の型と各要素の型を検査する","問題が無ければ契約に問題が無い旨を、あれば問題数を添えて 1 段落にする"],
#  "引数":{"tier":"資源の区分（storage_only, cpu_only, low_ram, gaming, workstation のいずれか）",
#         "preset":"プリセット名（空文字は不可）",
#         "contract_problems":"契約の問題の説明の一覧（空の一覧は問題なし）"},
#  "戻り値":{"summary":"日本語 1 段落の要約文"},
#  "副作用":{},
#  "エラー":{"ValueError":"tier が受け付けない値、preset が空文字（空白のみ含む）の時",
#           "TypeError":"tier や preset が文字列でない、contract_problems が一覧でない、または要素が文字列でない時"},
#  "補足":["問題が無ければ「契約に問題はありません。」で終える","問題がある時は問題数を「契約の問題は N 件あります。」と書く"]}
def summarize_resource_plan(tier, preset, contract_problems):
    # 型違いは推測で直さず TypeError にする
    if not isinstance(tier, str):
        raise TypeError("tier は文字列で指定してください")
    if not isinstance(preset, str):
        raise TypeError("preset は文字列で指定してください")
    if not isinstance(contract_problems, list):
        raise TypeError("contract_problems は文字列の一覧で指定してください")
    for problem in contract_problems:
        if not isinstance(problem, str):
            raise TypeError("contract_problems の要素は文字列で指定してください")

    # 区分は決められた値だけを受け付ける
    if tier not in _ALLOWED_TIERS:
        raise ValueError("tier は storage_only, cpu_only, low_ram, gaming, workstation のいずれかにしてください")

    # プリセットは空や空白だけを拒否し、前後の空白は取り除いて使う
    preset_name = preset.strip()
    if preset_name == "":
        raise ValueError("preset は空文字にできません")

    # 基本の文（区分とプリセット）を先に作る
    head = f"区分は {tier}、プリセットは {preset_name} です。"

    # 問題が無ければ、その旨だけを続ける
    if len(contract_problems) == 0:
        return head + "契約に問題はありません。"

    # 問題がある時は、件数を数えて続ける
    return head + f"契約の問題は {len(contract_problems)} 件あります。"
