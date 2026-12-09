package main

import (
	"context"
	"encoding/json"
	"path/filepath"
	"testing"
)

// {"責務":{"TestPackageRejectsBadInputsOverGo":"package の op に不正な要求を渡すと、Go の入口でエラーになることを確かめる（U193）"},
//
//	"処理":["存在しないパッケージの実行と、役割の無い build を送る","どちらもエラーになることを確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに場所を指すだけで、書かない"}}
func TestPackageRejectsBadInputsOverGo(t *testing.T) {
	missing := filepath.Join(t.TempDir(), "none")
	cases := []struct {
		op  string
		req map[string]any
	}{
		{"package_run", map[string]any{"package_dir": missing, "kind": "text", "text": "a"}},
		{"package_build", map[string]any{"out_dir": missing, "roles": map[string]any{}}},
	}
	for _, c := range cases {
		req, _ := json.Marshal(c.req)
		if _, err := runTrainer(context.Background(), c.op, req); err == nil {
			t.Fatalf("%s の不正な要求が拒否されていません: %s", c.op, req)
		}
	}
}
