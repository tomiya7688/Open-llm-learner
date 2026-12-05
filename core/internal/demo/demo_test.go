package demo

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/flow"
	"github.com/tomiya7688/open-llm-learner/core/internal/host"
	"github.com/tomiya7688/open-llm-learner/core/internal/mod"
	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// {"責務":{"hostInvoker":"Flowの呼出しを、Coreの host.Host へつなぐ（呼出元はFlow自身なので空）"},
//
//	"フィールド":{"h":"Core の host"}}
type hostInvoker struct {
	h *host.Host
}

// {"責務":{"Invoke":"Flowの呼出しを Host へ渡す"},
//
//	"引数":{"ctx":"期限と取消し","t":"呼出先","input":"入力"},"戻り値":{"output":"結果"}}
func (hi hostInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	return hi.h.Invoke(ctx, "", t, input)
}

// {"責務":{"buildPackage":"リポジトリの mod.json を使い、ビルドしたMODを入れたパッケージを作る"},
//
//	"処理":["mods/<id>/mod.json を読んで写す","cmd/mods/<name> をビルドしてbin/へ置く"],
//	"引数":{"t":"試験の枠","id":"MODのid","pkg":"cmd内のフォルダ名","bin":"entry.command の実行ファイル名"},
//	"戻り値":{"dir":"パッケージのフォルダ"}}
func buildPackage(t *testing.T, id, pkg, bin string) string {
	t.Helper()
	root := repoRoot(t)
	dir := filepath.Join(t.TempDir(), id)
	if err := os.MkdirAll(filepath.Join(dir, "bin"), 0o755); err != nil {
		t.Fatal(err)
	}
	manifest, err := os.ReadFile(filepath.Join(root, "mods", id, "mod.json"))
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(dir, "mod.json"), manifest, 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "bin", bin)
	build := exec.Command("go", "build", "-o", out, "./cmd/mods/"+pkg)
	build.Dir = filepath.Join(root, "core")
	if msg, err := build.CombinedOutput(); err != nil {
		t.Fatalf("MODのビルドに失敗: %v\n%s", err, msg)
	}
	return dir
}

// {"責務":{"repoRoot":"リポジトリのルートを探す（この試験ファイルから3つ上）"},"戻り値":{"root":"リポジトリのフォルダ"}}
func repoRoot(t *testing.T) string {
	t.Helper()
	_, file, _, ok := runtime.Caller(0)
	if !ok {
		t.Fatal("試験ファイルの場所が分かりません")
	}
	return filepath.Clean(filepath.Join(filepath.Dir(file), "..", "..", ".."))
}

// {"責務":{"TestFlowAcrossTwoMODs":"2つのMODを使う多段のFlowが、権限を付与した後に動くことを確かめる"},
//
//	"処理":["2つのMODをビルドして登録する","権限を付与せず実行すると拒否される","付与後、読み取りと大文字化の結果が終端に届く"]}
func TestFlowAcrossTwoMODs(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	fileDir := buildPackage(t, "official.file", "file", "file-mod")
	textDir := buildPackage(t, "official.text", "text", "text-mod")

	policy := permission.NewPolicy()
	h := host.New(policy)
	defer h.Shutdown()
	for _, dir := range []string{fileDir, textDir} {
		if _, err := h.Register(dir); err != nil {
			t.Fatal(err)
		}
	}

	src := filepath.Join(t.TempDir(), "note.txt")
	if err := os.WriteFile(src, []byte("hello\nworld"), 0o644); err != nil {
		t.Fatal(err)
	}
	f, err := flow.Parse([]byte(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"read","type":"mod","mod":"official.file","action":"read_text"},
		         {"id":"up","type":"mod","mod":"official.text","action":"upper"},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.path","to":"read.path"},{"from":"read.text","to":"up.text"},
		         {"from":"up.text","to":"end.text"}]}`))
	if err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	input := map[string]any{"path": src}

	// 権限が無い：読み取りは拒否される
	_, err = f.Run(ctx, hostInvoker{h}, input)
	var modErr *mod.Error
	if !errors.As(err, &modErr) || modErr.Code != permission.CodeDenied {
		t.Fatalf("権限が無いのに通りました: %v", err)
	}

	// 権限を付与する：2つのMODを通って結果が届く
	policy.Grant("official.file", "host.filesystem.read")
	res, err := f.Run(ctx, hostInvoker{h}, input)
	if err != nil {
		t.Fatal(err)
	}
	if res.Output["text"] != "HELLO\nWORLD" {
		t.Fatalf("結果が違います: %v", res.Output)
	}
	if res.Status["up"] != flow.StatusSucceeded {
		t.Fatalf("upの状態が違います: %v", res.Status)
	}
}
