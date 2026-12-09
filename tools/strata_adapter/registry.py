"""導入機のモデル登録簿。Strata が公開しているモデルの id だけを、Project のファイルに記録する。

APIキーは書かない（[権限と安全](../../docs/design/strata-runtime-adapter.md#5-権限と安全)に従う）。
"""

import json
import os
import tempfile


# {"責務":{"load_registry":"登録簿を読む。無ければ空の一覧を返す"},
#  "処理":["ファイルが無ければ空を返す","JSON の models を取り出す"],
#  "引数":{"path":"登録簿のパス"},"戻り値":{"models":"登録したモデル id の一覧"},
#  "エラー":"形式が違う時は ValueError"}
def load_registry(path):
    if not os.path.exists(path):
        return {"models": []}
    with open(path, encoding="utf-8") as f:
        try:
            doc = json.load(f)
        except ValueError as e:
            raise ValueError("登録簿を読めません（破損している可能性があります）") from e
    models = doc.get("models") if isinstance(doc, dict) else None
    if not isinstance(models, list) or not all(isinstance(m, str) for m in models):
        raise ValueError("登録簿の形式が違います")
    return {"models": models}


# {"責務":{"register_model":"Strata が公開しているモデルを登録簿に加える（重複はしない）"},
#  "処理":["公開されているモデル id を取る","含まれなければ ValueError にする","登録簿に加え、一時ファイルを経て書く"],
#  "引数":{"client":"StrataClient","model_id":"登録するモデル id","path":"登録簿のパス"},
#  "戻り値":{"models":"登録後のモデル id の一覧"},
#  "エラー":"Strata が公開していないモデルは ValueError"}
def register_model(client, model_id, path):
    available = {m.get("id") for m in client.list_models() if isinstance(m, dict)}
    if model_id not in available:
        raise ValueError(f"Strata が公開していないモデルです: {model_id}")
    models = load_registry(path)["models"]
    if model_id not in models:
        models.append(model_id)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump({"models": models}, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)
    return {"models": models}
