#!/usr/bin/env python3
# Strata の接続口（要求の形と応答の読取り）の純粋版。通信はせず、辞書の作成と読取りだけを行う。
# {"責務":{"module":"Strata の chat 要求の辞書を作り、応答の辞書から本文を取り出す。欠けた鍵は ValueError で知らせる"},
#  "処理":["要求は OpenAI 互換の chat の形（model と messages）にする","応答は choices の最初の候補の message.content を取り出す","形に合わない時は ValueError を出す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","外部":"なし（接続しない）"}}

MODEL_NAME = "strata"  # Strata 側で既定に使う模型名（strata_client.py と同じ値）
ROLE_USER = "user"


def _require_text(value, name):
    # {"責務":{"_require_text":"空でない文字列であることを確かめる"},
    #  "処理":["文字列でなければ ValueError","前後の空白を除いて空なら ValueError"],
    #  "引数":{"value":"確かめる値","name":"エラーに出す項目の名前"},
    #  "戻り値":"前後の空白を除いた文字列",
    #  "副作用":{"ファイル":"なし","外部":"なし"}}
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} は空でない文字列にしてください")
    return value.strip()


# {"責務":{"build_request":"Strata の chat 要求の辞書を作る"},
#  "処理":["model_id と prompt を空でない文字列として確かめる","messages を user の一件だけにする","model と messages を持つ辞書を返す"],
#  "引数":{"model_id":"模型の名前（空でない文字列）","prompt":"利用者の入力（空でない文字列）"},
#  "戻り値":"{\"model\": 模型名, \"messages\": [{\"role\": \"user\", \"content\": 入力}]} の辞書",
#  "副作用":{"ファイル":"なし","外部":"なし"},
#  "エラー":"model_id または prompt が空・文字列でない時は ValueError"}
def build_request(model_id, prompt):
    model = _require_text(model_id, "model_id")
    content = _require_text(prompt, "prompt")
    return {"model": model, "messages": [{"role": ROLE_USER, "content": content}]}


# {"責務":{"parse_response":"Strata の chat 応答の辞書から、本文と終了の理由を取り出す"},
#  "処理":["body が辞書か確かめる","choices の最初の候補があるか確かめる","候補の message.content が文字列か確かめる","本文と finish_reason（無ければ None）を返す"],
#  "引数":{"body":"Strata の応答の辞書（OpenAI 互換の chat の形）"},
#  "戻り値":"{\"text\": 本文, \"finish_reason\": 終了の理由または None} の辞書",
#  "副作用":{"ファイル":"なし","外部":"なし"},
#  "エラー":"choices・message・content の欠けや形が違う時は ValueError"}
def parse_response(body):
    if not isinstance(body, dict):
        raise ValueError("応答は辞書の形でなければなりません")
    choices = body.get("choices")
    if not isinstance(choices, list) or not choices:
        raise ValueError("応答に choices が無い、または空です")
    first = choices[0]
    if not isinstance(first, dict) or not isinstance(first.get("message"), dict):
        raise ValueError("choices[0] に message が無いか、形が違います")
    content = first["message"].get("content")
    if not isinstance(content, str):
        raise ValueError("message.content が文字列ではありません")
    return {"text": content, "finish_reason": first.get("finish_reason")}
