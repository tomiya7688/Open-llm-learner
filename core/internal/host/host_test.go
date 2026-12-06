package host

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/mod"
	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// {"責務":{"isHelper":"起動された名前が test. で始まる時は、模擬MODとして動くと決める"},
//
//	"処理":["実行ファイル名を見る（試験バイナリは host.test なので対象外）"],
//	"戻り値":{"ok":"模擬MODとして動くならtrue"}}
func isHelper() bool {
	return strings.HasPrefix(filepath.Base(os.Args[0]), "test.")
}

// {"責務":{"TestMain":"模擬MODとして起動された時は、echoとcallechoの振る舞いをして終わる"},
//
//	"処理":["名前で模擬MODかを決める","模擬MODなら応答して終わる","通常なら試験を行う"]}
func TestMain(m *testing.M) {
	if isHelper() {
		runHelper()
		os.Exit(0)
	}
	os.Exit(m.Run())
}

// {"責務":{"runHelper":"模擬MODとして応答する（echo・callecho）。自分のidはsymlinkの名前から決める"},
//
//	"処理":["helloに応答する","echoは入力を返す","callechoはtest.helperのechoをCore経由で呼ぶ","shutdownで終わる"]}
func runHelper() {
	reader := protocol.NewReader(os.Stdin)
	writer := protocol.NewWriter(os.Stdout)
	id := filepath.Base(os.Args[0])
	callReplies := make(chan protocol.Message, 4)
	for {
		msg, err := reader.Next()
		if err != nil {
			return
		}
		switch msg.Type {
		case protocol.TypeHello:
			_ = writer.Write(protocol.Message{Type: protocol.TypeHello, Protocol: protocol.Version,
				Mod: &protocol.Identity{ID: id, Version: "0.1.0"}})
		case protocol.TypeInvoke:
			switch msg.Action {
			case "echo":
				_ = writer.Write(protocol.Message{Type: protocol.TypeResult, ID: msg.ID, Output: msg.Input})
			case "callecho":
				// 応答の待ちは別の処理で行う（読み取りを止めると、Coreの応答を受け取れないため）
				go func(id string, input json.RawMessage) {
					_ = writer.Write(protocol.Message{Type: protocol.TypeCall, ID: "c-" + id, Parent: id,
						Target: &protocol.Target{Mod: "test.helper", Action: "echo"}, Input: input})
					reply := <-callReplies
					if reply.Type == protocol.TypeCallResult {
						_ = writer.Write(protocol.Message{Type: protocol.TypeResult, ID: id, Output: reply.Output})
					} else {
						_ = writer.Write(protocol.Message{Type: protocol.TypeError, ID: id,
							Error: &protocol.Error{Code: "CALL_FAILED", Message: reply.Error.Code}})
					}
				}(msg.ID, msg.Input)
			}
		case protocol.TypeCallResult, protocol.TypeCallError:
			callReplies <- msg
		case protocol.TypeShutdown:
			_ = writer.Write(protocol.Message{Type: protocol.TypeShutdownAck})
			return
		}
	}
}

// {"責務":{"writePackage":"MODパッケージのフォルダを作る（mod.jsonと、自分自身へのsymlinkのbin/）"},
//
//	"引数":{"t":"試験の枠","root":"置き場","id":"MODのid","manifest":"mod.jsonの中身（JSON）"},
//	"戻り値":{"dir":"パッケージのフォルダ"}}
func writePackage(t *testing.T, root, id, manifest string) string {
	t.Helper()
	dir := filepath.Join(root, id)
	if err := os.MkdirAll(filepath.Join(dir, "bin"), 0o755); err != nil {
		t.Fatal(err)
	}
	exe, err := os.Executable()
	if err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink(exe, filepath.Join(dir, "bin", id)); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(dir, "mod.json"), []byte(manifest), 0o644); err != nil {
		t.Fatal(err)
	}
	return dir
}

// {"責務":{"manifestFor":"試験用のmod.json（echo動作を1つ持つ）を作る"},
//
//	"引数":{"id":"MODのid","extra":"追加の欄（JSONの断片、先頭にカンマを付ける）"},"戻り値":{"json":"mod.jsonの内容"}}
func manifestFor(id, capability, extra string) string {
	return `{"format":"open-llm-learner.mod","format_version":"1","id":"` + id + `","version":"0.1.0",` +
		`"protocol":"1.0","entry":{"command":"bin/` + id + `"},` +
		`"provides":{"echo":{"capability":"` + capability + `"}}` + extra + `}`
}

// {"責務":{"callerManifest":"別のMODを呼ぶ動作（callecho）を持つ、試験用のmod.jsonを作る"},
//
//	"引数":{"id":"MODのid","extra":"追加の欄（JSONの断片、先頭にカンマを付ける）"},"戻り値":{"json":"mod.jsonの内容"}}
func callerManifest(id, extra string) string {
	return `{"format":"open-llm-learner.mod","format_version":"1","id":"` + id + `","version":"0.1.0",` +
		`"protocol":"1.0","entry":{"command":"bin/` + id + `"},` +
		`"provides":{"callecho":{"capability":"text.call"}}` + extra + `}`
}

// {"責務":{"TestPermissionDeniedUntilGranted":"権限が付与されるまで呼出が拒否され、付与後に通ることを確かめる"},
//
//	"処理":["権限を宣言したMODを登録する","付与前は PERMISSION_DENIED になることを見る","付与後は結果が返ることを見る"]}
func TestPermissionDeniedUntilGranted(t *testing.T) {
	root := t.TempDir()
	dir := writePackage(t, root, "test.helper", manifestFor("test.helper", "text.echo",
		`,"permissions":["host.environment"]`))
	policy := permission.NewPolicy()
	h := New(policy)
	defer h.Shutdown()
	if _, err := h.Register(dir); err != nil {
		t.Fatal(err)
	}
	if err := h.Bind("text.echo", "test.helper"); err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	_, err := h.Invoke(ctx, "", protocol.Target{Capability: "text.echo"}, json.RawMessage(`"a"`))
	var modErr *mod.Error
	if !errors.As(err, &modErr) || modErr.Code != permission.CodeDenied {
		t.Fatalf("付与前は PERMISSION_DENIED を期待しました: %v", err)
	}

	policy.Grant("test.helper", "host.environment")
	out, err := h.Invoke(ctx, "", protocol.Target{Capability: "text.echo"}, json.RawMessage(`"a"`))
	if err != nil || string(out) != `"a"` {
		t.Fatalf("付与後は結果を期待しました: %s %v", out, err)
	}
}

// {"責務":{"TestCallRequiresDependency":"MOD間の呼出は、呼出元が依存を宣言している時だけ通ることを確かめる"},
//
//	"処理":["依存を宣言しない呼出元からcallを送ると拒否される","依存を宣言した呼出元なら結果が返る"]}
func TestCallRequiresDependency(t *testing.T) {
	root := t.TempDir()
	provider := writePackage(t, root, "test.helper", manifestFor("test.helper", "text.echo", ""))
	noDep := writePackage(t, root, "test.caller", callerManifest("test.caller", ""))
	withDep := writePackage(t, root, "test.caller2", callerManifest("test.caller2",
		`,"dependencies":[{"id":"test.helper"}]`))

	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	// 依存なし: callecho は PERMISSION_DENIED で失敗する
	h := New(permission.NewPolicy())
	defer h.Shutdown()
	if _, err := h.Register(provider); err != nil {
		t.Fatal(err)
	}
	if _, err := h.Register(noDep); err != nil {
		t.Fatal(err)
	}
	_ = h.Bind("text.echo", "test.helper")
	_ = h.Bind("text.call", "test.caller")
	_, err := h.Invoke(ctx, "", protocol.Target{Capability: "text.call"}, json.RawMessage(`1`))
	if err == nil {
		t.Fatal("依存が無いのに呼出が通りました")
	}
	var modErr *mod.Error
	if !errors.As(err, &modErr) || modErr.Code != "CALL_FAILED" {
		t.Fatalf("呼出元の失敗を期待しました: %v", err)
	}

	// 依存あり: 同じ呼出が通る
	h2 := New(permission.NewPolicy())
	defer h2.Shutdown()
	if _, err := h2.Register(provider); err != nil {
		t.Fatal(err)
	}
	if _, err := h2.Register(withDep); err != nil {
		t.Fatal(err)
	}
	_ = h2.Bind("text.call", "test.caller2")
	out, err := h2.Invoke(ctx, "", protocol.Target{Capability: "text.call"}, json.RawMessage(`{"k":2}`))
	if err != nil || string(out) != `{"k":2}` {
		t.Fatalf("依存ありの呼出は結果を返すべきです: %s %v", out, err)
	}
}

// {"責務":{"TestBindingErrors":"未束縛の能力、未提供の能力、重複登録を誤りにすることを確かめる"},
//
//	"処理":["未束縛の能力を呼ぶ","能力を提供しないMODを束縛する","同じidを2回登録する"]}
func TestBindingErrors(t *testing.T) {
	root := t.TempDir()
	dir := writePackage(t, root, "test.helper", manifestFor("test.helper", "text.echo", ""))
	h := New(permission.NewPolicy())
	defer h.Shutdown()
	if _, err := h.Register(dir); err != nil {
		t.Fatal(err)
	}
	if _, err := h.Register(dir); err == nil {
		t.Fatal("同じidの重複登録を拒否すべきです")
	}
	if err := h.Bind("other.cap", "test.helper"); err == nil {
		t.Fatal("能力を提供しないMODの束縛を拒否すべきです")
	}
	_, err := h.Invoke(context.Background(), "", protocol.Target{Capability: "text.echo"}, nil)
	var modErr *mod.Error
	if !errors.As(err, &modErr) || modErr.Code != codeCapabilityMissing {
		t.Fatalf("未束縛の能力は CAPABILITY_NOT_FOUND を期待しました: %v", err)
	}
}
