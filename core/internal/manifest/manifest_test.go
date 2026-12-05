package manifest

import (
	"errors"
	"testing"
)

// {"責務":{"TestParseAcceptsValidManifest":"必須欄が揃ったmod.jsonを読め、concurrencyの既定値が入ることを確かめる"},
//
//	"処理":["必須欄だけの mod.json を読む","concurrency が serial になることを見る"]}
func TestParseAcceptsValidManifest(t *testing.T) {
	m, err := Parse([]byte(`{"format":"open-llm-learner.mod","format_version":"1","id":"official.file",
		"version":"0.1.0","protocol":"1.0","entry":{"command":"bin/file-mod"},
		"permissions":["host.filesystem.read"],"provides":{"read_text":{"capability":"filesystem.read_text"}}}`))
	if err != nil {
		t.Fatal(err)
	}
	if m.Concurrency != "serial" || m.Provides["read_text"].Capability != "filesystem.read_text" {
		t.Fatalf("読み取りの内容が違います: %+v", m)
	}
}

// {"責務":{"TestParseRejectsInvalidManifest":"必須欄の欠落・形式違い・値の誤りを拒否することを確かめる"},
//
//	"処理":["形式名、id、provides、concurrency、権限の書式をそれぞれ壊す","すべて ErrInvalid になることを見る"]}
func TestParseRejectsInvalidManifest(t *testing.T) {
	base := `"format":"open-llm-learner.mod","format_version":"1","id":"a.b","version":"0.1.0","protocol":"1.0","entry":{"command":"bin/x"},"provides":{}`
	cases := map[string]string{
		"形式名違い":         `{"format":"other","format_version":"1","id":"a.b","version":"0.1.0","protocol":"1.0","entry":{"command":"x"},"provides":{}}`,
		"idなし":          `{"format":"open-llm-learner.mod","format_version":"1","version":"0.1.0","protocol":"1.0","entry":{"command":"x"},"provides":{}}`,
		"providesなし":    `{"format":"open-llm-learner.mod","format_version":"1","id":"a.b","version":"0.1.0","protocol":"1.0","entry":{"command":"x"}}`,
		"能力名なし":         `{"format":"open-llm-learner.mod","format_version":"1","id":"a.b","version":"0.1.0","protocol":"1.0","entry":{"command":"x"},"provides":{"r":{}}}`,
		"concurrency誤り": `{` + base + `,"concurrency":"many"}`,
		"権限の空白":         `{` + base + `,"permissions":["host net"]}`,
	}
	for name, data := range cases {
		t.Run(name, func(t *testing.T) {
			_, err := Parse([]byte(data))
			if !errors.Is(err, ErrInvalid) {
				t.Fatalf("ErrInvalid を期待しましたが %v でした", err)
			}
		})
	}
}
