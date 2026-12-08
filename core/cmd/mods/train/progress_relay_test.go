package main

import (
	"context"
	"strings"
	"testing"
)

// {"責務":{"TestRelayReadsResultAfterBrokenEvent":"壊れた EVENT 行があっても、後の EVENT と RESULT は読み続けて結果を取ることを確かめる"},
//
//	"処理":["壊れた EVENT 行、正しい EVENT 行、RESULT 行を順に流し、RESULT が取れることを確かめる"]}
func TestRelayReadsResultAfterBrokenEvent(t *testing.T) {
	in := "EVENT: {壊れた\n" +
		"EVENT: {\"name\":\"progress\",\"data\":{\"step\":10}}\n" +
		"RESULT: {\"ok\":true}\n"
	got := relayLines(context.Background(), strings.NewReader(in))
	if got != `{"ok":true}` {
		t.Fatalf("壊れた EVENT の後で結果を取れない: %q", got)
	}
}

// {"責務":{"TestRelayWithoutResultIsEmpty":"RESULT 行が無い出力では、結果が空になることを確かめる（MOD はこれを誤りとして扱う）"},
//
//	"処理":["EVENT 行だけを流し、結果が空であることを確かめる"]}
func TestRelayWithoutResultIsEmpty(t *testing.T) {
	in := "EVENT: {\"name\":\"progress\",\"data\":{\"step\":1}}\n"
	if got := relayLines(context.Background(), strings.NewReader(in)); got != "" {
		t.Fatalf("結果が無いのに値が出た: %q", got)
	}
}

// {"責務":{"TestRelayKeepsLastResult":"RESULT 行が複数あれば、最後のものを結果にすることを確かめる"},
//
//	"処理":["RESULT を二行流し、後の行が結果になることを確かめる"]}
func TestRelayKeepsLastResult(t *testing.T) {
	in := "RESULT: {\"n\":1}\nRESULT: {\"n\":2}\n"
	if got := relayLines(context.Background(), strings.NewReader(in)); got != `{"n":2}` {
		t.Fatalf("最後の結果になっていない: %q", got)
	}
}
