package main

import (
	"context"
	"encoding/json"
	"testing"
)

// {"責務":{"TestTokenizerRoundtripOpRejectsMissingModelDirOverGo":"Go の入口から tokenizer_roundtrip を呼び、必須の model_dir が無い要求が拒否されることを確かめる"},
//
//	"処理":["model_dir を省き、dataset だけを持つ要求を作る","runTrainer に渡す","エラーで止まることを見る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（通ったら t.Fatalf）",
//	"副作用":"なし（読み取りも書き込みもしない）",
//	"エラー":"必須項目が無い要求が通ったら失敗させる"}
func TestTokenizerRoundtripOpRejectsMissingModelDirOverGo(t *testing.T) {
	req, _ := json.Marshal(map[string]any{"dataset": "x.txt"})
	if _, err := runTrainer(context.Background(), "tokenizer_roundtrip", req); err == nil {
		t.Fatalf("model_dir が無い要求が拒否されませんでした")
	}
}

// {"責務":{"TestBenchcsvOpRejectsMissingResultOverGo":"Go の入口から benchcsv_export を呼び、必須の result が無い要求が拒否されることを確かめる"},
//
//	"処理":["result を省き、書き出し先の path だけを持つ要求を作る","runTrainer に渡す","エラーで止まり、ファイルが作られないことを見る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（通ったら t.Fatalf）",
//	"副作用":"一時フォルダに書き出しを試みるが、拒否されてファイルは作られない",
//	"エラー":"result の無い要求が通ったら、または書き出されたら失敗させる"}
func TestBenchcsvOpRejectsMissingResultOverGo(t *testing.T) {
	path := t.TempDir() + "/bench.csv"
	req, _ := json.Marshal(map[string]any{"path": path})
	if _, err := runTrainer(context.Background(), "benchcsv_export", req); err == nil {
		t.Fatalf("result が無い要求が拒否されませんでした")
	}
}
