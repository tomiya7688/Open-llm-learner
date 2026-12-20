# 会話の発言列を、トークン予算に収まる範囲で新しい順に残す純粋な関数を提供する。
# 外部への通信・ファイルの読み書き・画面や学習本体への配線は行わない。
# {"責務":{"module":"会話の発言列からトークン予算内に収まる新しい発言を選ぶ"},
#  "処理":["_validate_messages: 発言列と各発言の型・値を検査する","_validate_budget: 予算が 1 以上の int か検査する","trim_context: 新しい発言から順に、予算内に収まる限り残す"],
#  "補足":"収まらない発言が出た時点で、それより古い発言はすべて落とす。これは会話を途中で飛ばさないためである。"}


# {"責務":{"_validate_messages":"発言列と、各発言の role・text・tokens の型と値を検査する"},
#  "処理":["messages が list か確かめる","各要素が dict で、role と text が str、tokens が 0 以上の int（bool は除く）か確かめる"],
#  "引数":{"messages":"検査する発言列"},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"型や値が不正な時は ValueError"}
def _validate_messages(messages):
    if not isinstance(messages, list):
        raise ValueError("messages は list で指定してください")
    for index, message in enumerate(messages):
        if not isinstance(message, dict):
            raise ValueError(f"messages[{index}] は dict で指定してください")
        role = message.get("role")
        text = message.get("text")
        tokens = message.get("tokens")
        if not isinstance(role, str):
            raise ValueError(f"messages[{index}]['role'] は str で指定してください")
        if not isinstance(text, str):
            raise ValueError(f"messages[{index}]['text'] は str で指定してください")
        # bool は int の一種だが、トークン数としては意味がないので拒否する
        if isinstance(tokens, bool) or not isinstance(tokens, int):
            raise ValueError(f"messages[{index}]['tokens'] は int で指定してください")
        if tokens < 0:
            raise ValueError(f"messages[{index}]['tokens'] は 0 以上で指定してください")


# {"責務":{"_validate_budget":"トークン予算が 1 以上の int であるかを検査する"},
#  "処理":["bool を除いた int か確かめる","1 以上か確かめる"],
#  "引数":{"budget_tokens":"検査するトークン予算"},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"int でない、bool、または 1 未満の時は ValueError"}
def _validate_budget(budget_tokens):
    # True や False は int の一種だが、予算としては受け付けない
    if isinstance(budget_tokens, bool) or not isinstance(budget_tokens, int):
        raise ValueError("budget_tokens は int で指定してください")
    if budget_tokens < 1:
        raise ValueError("budget_tokens は 1 以上で指定してください")


# {"責務":{"trim_context":"会話の発言列を新しい順に読み、トークン予算に収まる発言だけを残す"},
#  "処理":["発言列と予算を検査する","末尾（最新）から順に、合計が予算以下に収まる限り発言を選ぶ","最新の 1 件は予算を超えても必ず残す","選んだ番号を古い順（昇順）に並べ直す"],
#  "引数":{"messages":"古い順の発言の列。各要素は role・text（str）と tokens（0 以上の int）を持つ dict",
#         "budget_tokens":"残す発言の合計トークンの上限（1 以上の int）"},
#  "戻り値":{"kept":"残した発言の 0 始まりの番号（昇順）",
#           "dropped":"落とした発言の件数",
#           "total_tokens":"残した発言の合計トークン数"},
#  "副作用":"引数の発言列や dict は書き換えない",
#  "エラー":"messages が list でない、要素や値が不正、または budget_tokens が int でない・bool・1 未満の時は ValueError",
#  "補足":"発言が空なら kept・dropped・total_tokens が 0 の結果を返す。最新 1 件が予算を超える時は、その 1 件だけを残し total_tokens は予算を超える。"}
def trim_context(messages, budget_tokens):
    _validate_messages(messages)
    _validate_budget(budget_tokens)

    # 新しい発言（末尾）から順に、予算内に収まる限り選ぶ
    selected = []
    total = 0
    for index in range(len(messages) - 1, -1, -1):
        tokens = messages[index]["tokens"]
        # 最新の 1 件は予算を超えても残し、会話が空にならないようにする
        is_latest = index == len(messages) - 1
        if not is_latest and total + tokens > budget_tokens:
            # ここで止めると、これより古い発言はすべて落ちる
            break
        selected.append(index)
        total += tokens

    # 古い順に戻して返す
    kept = sorted(selected)
    return {
        "kept": kept,
        "dropped": len(messages) - len(kept),
        "total_tokens": total,
    }
