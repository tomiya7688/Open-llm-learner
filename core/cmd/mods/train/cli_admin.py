# CLI から監査の確認（--audit-query）とトークンの検査（--check-tokens）を行う管理用の部品（U567）。
# {"責務":{"module":"serve_main の起動口から呼ばれ、監査記録の検索結果とトークン表の状態を標準出力へ出す"},
#  "処理":["audit_log.search_records と tokens.load_with_expiry・is_expired をそのまま再利用する","不正な引数・無いファイルは日本語で標準エラーへ書き、終了コード 2 を返す"],
#  "引数":{},"戻り値":{},"副作用":{"出力":"標準出力へ結果、標準エラーへ拒否の理由"},
#  "エラー":"引数の誤りは終了コード 2",
#  "補足":["トークンの値は表示しない（名前・期限・有効かどうかだけ）","監査の出力は記録の 4 項目（time・user・op・result）だけで、秘密の値は元々含まれない"]}
import argparse
import json
import os
import sys

import audit_log
import tokens

ADMIN_FLAGS = ("--audit-query", "--check-tokens")  # 管理用の動作を選ぶ引数
AUDIT_ENV = "OLL_SERVE_AUDIT_LOG"  # 監査記録ファイルの環境変数（serve_main と同じ）


# {"責務":{"_Parser":"argparse の誤りを日本語で標準エラーへ書き、終了コード 2 にする"}}
class _Parser(argparse.ArgumentParser):
    # {"責務":{"error":"引数の誤りを日本語で出して終了する"},"引数":{"message":"argparse の説明（出さない）"},"戻り値":"なし（SystemExit(2)）"}
    def error(self, message):
        print("引数が不正です。--audit-query か --check-tokens と、各オプションの形を確かめてください", file=sys.stderr)
        raise SystemExit(2)


# {"責務":{"build_parser":"管理用の引数の定義を作る"},"引数":{},"戻り値":"argparse.ArgumentParser"}
def build_parser():
    p = _Parser(description="監査の確認とトークンの検査", add_help=True)
    p.add_argument("--audit-query", action="store_true", help="監査記録を検索して JSON 行で出す")
    p.add_argument("--check-tokens", action="store_true", help="トークンの表の名前・期限・有効かを出す（値は出さない）")
    p.add_argument("--audit-file", help="監査記録ファイル（省略時は OLL_SERVE_AUDIT_LOG）")
    p.add_argument("--tokens-file", help="トークンの表のファイル（省略時は OLL_SERVE_TOKENS_FILE）")
    p.add_argument("--user")
    p.add_argument("--op")
    p.add_argument("--result")
    p.add_argument("--since", help="開始時刻 YYYY-MM-DDTHH:MM:SSZ")
    p.add_argument("--until", help="終了時刻 YYYY-MM-DDTHH:MM:SSZ")
    p.add_argument("--limit", type=int, default=audit_log.SEARCH_LIMIT_DEFAULT, help="件数（1〜1000）")
    return p


# {"責務":{"is_admin_argv":"引数に管理用の動作が含まれるかを返す"},"引数":{"argv":"引数の一覧"},"戻り値":"bool"}
def is_admin_argv(argv):
    return any(a in ADMIN_FLAGS for a in argv)


# {"責務":{"_audit_query":"監査記録を検索して JSON 行で標準出力へ出す"},
#  "処理":["ファイルの指定・存在を確かめる","audit_log.search_records に条件を渡し、形の誤りは理由を日本語で出す"],
#  "引数":{"args":"解析済みの引数"},"戻り値":"終了コード（0 または 2）","副作用":{"出力":"1 件 1 行の JSON"}}
def _audit_query(args):
    path = args.audit_file or os.environ.get(AUDIT_ENV)
    if not path:
        print(f"監査記録のファイルを --audit-file か {AUDIT_ENV} で指定してください", file=sys.stderr)
        return 2
    if not os.path.isfile(path):
        print("監査記録のファイルがありません", file=sys.stderr)
        return 2
    try:
        hits = audit_log.search_records(path, user=args.user, op=args.op, result=args.result,
                                        since=args.since, until=args.until, limit=args.limit)
    except audit_log.AuditError as exc:
        print(f"監査の条件が不正です: {exc}", file=sys.stderr)
        return 2
    for rec in hits:
        # 4 項目だけを明示して出す（将来項目が増えても秘密を漏らさないため）
        print(json.dumps({k: rec[k] for k in ("time", "user", "op", "result")}, ensure_ascii=False))
    return 0


# {"責務":{"_check_tokens":"トークンの表の名前・期限・有効かを出す（値は出さない）"},
#  "処理":["表のファイルの指定・存在を確かめる","tokens.load_with_expiry で読み、名前順に 名前・期限・状態 を JSON 行で出す","期限が過ぎていれば状態を 期限切れ とする"],
#  "引数":{"args":"解析済みの引数","now":"現在時刻（試験用。省略時は UTC の今）"},"戻り値":"終了コード（0 または 2）","副作用":{"出力":"1 名前 1 行の JSON"},
#  "補足":["表の形の誤りは理由（トークンの値を含まない）を出して 2"]}
def _check_tokens(args, now=None):
    path = args.tokens_file or os.environ.get(tokens.FILE_ENV)
    if not path:
        print(f"トークンの表のファイルを --tokens-file か {tokens.FILE_ENV} で指定してください", file=sys.stderr)
        return 2
    if not os.path.isfile(path):
        print("トークンの表のファイルがありません", file=sys.stderr)
        return 2
    try:
        table, expiry = tokens.load_with_expiry({tokens.FILE_ENV: path})
    except ValueError as exc:
        print(f"トークンの表が不正です: {exc}", file=sys.stderr)
        return 2
    for name in sorted(table):
        state = "期限切れ" if tokens.is_expired(name, expiry, now) else "有効"
        print(json.dumps({"name": name, "expiry": expiry.get(name), "status": state}, ensure_ascii=False))
    return 0


# {"責務":{"run":"管理用の引数を解析して監査の確認かトークンの検査を実行する"},
#  "処理":["両方同時の指定は拒否する","audit-query の時だけ件数・期間の形を audit_log に検査させる"],
#  "引数":{"argv":"引数の一覧","now":"現在時刻（試験用）"},"戻り値":"終了コード（0 または 2）"}
def run(argv, now=None):
    args = build_parser().parse_args(argv)
    if args.audit_query and args.check_tokens:
        print("--audit-query と --check-tokens は同時に指定できません", file=sys.stderr)
        return 2
    return _audit_query(args) if args.audit_query else _check_tokens(args, now)
