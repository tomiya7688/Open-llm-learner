"""プリセットの基底モデルを、利用者の環境へ取得するインストール補助（標準ライブラリのみ）。

使い方:
  python3 preset_install.py <preset.json> --dest <保存先ディレクトリ>            # 計画とライセンスの表示のみ
  python3 preset_install.py <preset.json> --dest <保存先ディレクトリ> --download  # 実際に取得する

本プロジェクトは基底モデルを再配布しない。取得元（source）から利用者が取得する。
設計: docs/design/presets-and-templates.md の「基底モデルとライセンス」
"""

import argparse
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request

ALLOWED_SCHEMES = {"http", "https"}
BASE_MODEL_REQUIRED = ("name", "source", "license")


class PresetError(Exception):
    """プリセットの形式が正しくない時の例外。"""


# {"責務":{"load_preset":"プリセットのJSONを読み、必要な項目を検査する"},
#  "処理":["JSONを読む","format と format_version を確かめる","base_model があれば必須項目を確かめる"],
#  "引数":{"path":"プリセットのJSONファイル"},"戻り値":{"preset":"検査済みの辞書"},
#  "エラー":{"PresetError":"形式が正しくない"}}
def load_preset(path):
    with open(path, encoding="utf-8") as f:
        try:
            preset = json.load(f)
        except json.JSONDecodeError as e:
            raise PresetError(f"JSONとして読めません: {e}") from e
    if preset.get("format") != "open-llm-learner.model-preset" or preset.get("format_version") != 1:
        raise PresetError("モデルプリセットの形式ではありません。")
    base = preset.get("base_model")
    if base is not None:
        missing = [k for k in BASE_MODEL_REQUIRED if not base.get(k)]
        if missing:
            raise PresetError(f"base_model に必須項目がありません: {', '.join(missing)}")
        sources_list(base)
    return preset


# {"責務":{"sources_list":"取得元を、URLの一覧として取り出す"},
#  "処理":["文字列なら1件の一覧にする","配列ならそのまま使う","空やURL以外の型は拒否する"],
#  "引数":{"base":"base_model の辞書"},"戻り値":{"urls":"取得元URLの一覧"},
#  "エラー":{"PresetError":"取得元の形式が正しくない"}}
def sources_list(base):
    src = base["source"]
    if isinstance(src, str):
        urls = [src]
    elif isinstance(src, list) and src and all(isinstance(u, str) and u for u in src):
        urls = list(src)
    else:
        raise PresetError("base_model.source は、URLの文字列か、1件以上のURL文字列の配列にしてください。")
    return urls


# {"責務":{"install_plan":"取得先とライセンスを、利用者に見せる計画にまとめる"},
#  "処理":["基底モデルがなければ取得は不要と返す","取得先ごとに保存ファイル名を決める","ライセンス情報を計画に含める"],
#  "引数":{"preset":"検査済みのプリセット","dest":"保存先ディレクトリ"},
#  "戻り値":{"plan":"name, sources, targets, license, license_url を含む辞書、または None"}}
def install_plan(preset, dest):
    base = preset.get("base_model")
    if not base:
        return None
    urls = sources_list(base)
    targets = []
    for url in urls:
        filename = os.path.basename(urllib.parse.urlparse(url).path) or "model.bin"
        targets.append(os.path.join(dest, filename))
    return {
        "name": base["name"],
        "sources": urls,
        "targets": targets,
        "license": base["license"],
        "license_url": base.get("license_url", ""),
        "sha256": hashes_list(base, urls),
    }


# {"責務":{"hashes_list":"取得元ごとの期待するSHA-256を、取得元と同じ順の一覧にする"},
#  "処理":["sha256が無ければ、すべてNoneの一覧を返す","文字列なら1件の時だけ受け入れる","配列なら取得元と同じ件数か確かめる"],
#  "引数":{"base":"base_model の辞書","urls":"取得元URLの一覧"},
#  "戻り値":{"hashes":"取得元ごとのSHA-256（無い時はNone）"},"エラー":{"PresetError":"件数が合わない、または形式が違う"}}
def hashes_list(base, urls):
    value = base.get("sha256")
    if value is None:
        return [None] * len(urls)
    if isinstance(value, str):
        if len(urls) != 1:
            raise PresetError("分割された取得元には、sha256を配列で書いてください")
        return [value.lower()]
    if isinstance(value, list) and len(value) == len(urls):
        return [str(v).lower() for v in value]
    raise PresetError("sha256は、取得元と同じ件数の配列で書いてください")


# {"責務":{"license_notice":"利用者に表示するライセンス文を作る"},
#  "処理":["モデル名・ライセンス名・取得元を並べる","ライセンス本文のURLがあれば添える"],
#  "引数":{"plan":"install_plan の戻り値"},"戻り値":{"text":"表示用の文字列"}}
def license_notice(plan):
    lines = [
        f"モデル: {plan['name']}",
        f"ライセンス: {plan['license']}",
    ]
    for url in plan["sources"]:
        lines.append(f"取得元: {url}")
    if plan["license_url"]:
        lines.append(f"ライセンス本文: {plan['license_url']}")
    lines.append("このモデルは、上記のライセンスに従って利用してください。")
    return "\n".join(lines)


# {"責務":{"fetch":"取得元から保存先へファイルを取得する"},
#  "処理":["取得元のスキームが http か https か確かめる","一時ファイルへ書きながらSHA-256を計算する",
#         "期待するSHA-256があれば一致を確かめ、違えば一時ファイルを消して失敗させる","一致後に名前を変える","保存先が既にあれば拒否する"],
#  "引数":{"source":"取得元URL","target":"保存先のファイルパス","timeout":"秒数","expected_sha256":"期待するSHA-256（任意）"},
#  "戻り値":{"target":"保存したファイルパス"},
#  "エラー":{"PresetError":"スキームが不正、保存先が既にある、またはSHA-256が一致しない"}}
def fetch(source, target, timeout=60.0, expected_sha256=None):
    scheme = urllib.parse.urlparse(source).scheme.lower()
    if scheme not in ALLOWED_SCHEMES:
        raise PresetError(f"取得元のスキームは http または https だけです: {scheme or '(なし)'}")
    if os.path.exists(target):
        raise PresetError(f"保存先が既にあります（上書きしません）: {target}")
    os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
    part = target + ".part"
    digest = hashlib.sha256()
    with urllib.request.urlopen(source, timeout=timeout) as res, open(part, "wb") as out:
        while True:
            chunk = res.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
            digest.update(chunk)
    if expected_sha256 is not None and digest.hexdigest() != expected_sha256:
        os.remove(part)  # 壊れた、または違うファイルは残さない
        raise PresetError(f"SHA-256が一致しません。取得したファイルは消しました: {target}")
    os.replace(part, target)
    return target


# {"責務":{"main":"コマンドとして計画の表示と取得を行う"},
#  "処理":["引数を読む","プリセットを検査する","計画とライセンスを表示する","--download があれば取得する"],
#  "引数":{"argv":"コマンドライン引数"},"戻り値":{"code":"終了コード"}}
def main(argv=None):
    parser = argparse.ArgumentParser(description="プリセットの基底モデルを取得する（ライセンスを表示）")
    parser.add_argument("preset")
    parser.add_argument("--dest", required=True)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args(argv)
    try:
        preset = load_preset(args.preset)
        plan = install_plan(preset, args.dest)
        if plan is None:
            print("このプリセットには基底モデルがありません。取得は不要です。")
            return 0
        print(license_notice(plan))
        for target in plan["targets"]:
            print(f"保存先: {target}")
        if not args.download:
            print("取得するには --download を付けてください。")
            return 0
        for target in plan["targets"]:
            if os.path.exists(target):
                raise PresetError(f"保存先が既にあります（上書きしません）: {target}")
        for url, target, digest in zip(plan["sources"], plan["targets"], plan["sha256"]):
            fetch(url, target, expected_sha256=digest)
        print("取得が完了しました。")
        return 0
    except (PresetError, OSError) as e:
        print(f"エラー: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
