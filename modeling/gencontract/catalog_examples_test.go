package gencontract

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// Exercise every advertised model, not just the one per binary used for the
// full conformance fault matrix. This checks the CLI and emitted bytes, not
// whether the model describes correct application behavior.
func TestCatalogExamples(t *testing.T) {
	root, profiles, generators := catalogRegistries(t)
	for _, profile := range profiles.Profiles {
		g, ok := generators[profile.Generator]
		if !ok {
			t.Fatalf("%s: generator %q is not registered", profile.Profile, profile.Generator)
		}
		if len(profile.Examples) == 0 {
			t.Fatalf("%s: no model examples", profile.Profile)
		}
		for _, example := range profile.Examples {
			t.Run(profile.Profile+"/"+example, func(t *testing.T) {
				source := requireRegularFile(t, root, example)
				raw, err := os.ReadFile(source)
				if err != nil {
					t.Fatal(err)
				}
				c := catalogChecker(t, root, g, profile.Profile, source, raw)
				checkCatalogExample(t, c)
				if after, err := os.ReadFile(source); err != nil || !bytes.Equal(raw, after) {
					t.Fatalf("catalog model changed: %v", err)
				}
			})
		}
	}
}

func catalogRegistries(t *testing.T) (string, profileRegistry, map[string]generatorEntry) {
	t.Helper()
	root, err := filepath.Abs("../..")
	if err != nil {
		t.Fatal(err)
	}
	var profiles profileRegistry
	decodeStrict(t, "../profiles.json", &profiles)
	if profiles.RegistryVersion != "foundry-profile-registry/v1" || len(profiles.Profiles) == 0 {
		t.Fatal("missing or unsupported profile registry")
	}
	var generators struct {
		RegistryVersion string           `json:"registryVersion"`
		Generators      []generatorEntry `json:"generators"`
	}
	decodeStrict(t, "generators.json", &generators)
	if generators.RegistryVersion != "foundry-generator-registry/v1" {
		t.Fatal("unsupported generator registry")
	}
	byID := map[string]generatorEntry{}
	for _, g := range generators.Generators {
		if _, exists := byID[g.ID]; exists {
			t.Fatalf("duplicate generator %q", g.ID)
		}
		byID[g.ID] = g
	}
	return root, profiles, byID
}

func catalogChecker(t *testing.T, root string, g generatorEntry, profile, source string, raw []byte) *checker {
	t.Helper()
	// Copy the model before launching the binary. Only scratch inputs are
	// exposed to the process, and runRO observes their directory and CWD.
	c := &checker{
		g:       Generator{ID: g.ID, Profile: profile, Bin: goBuild(t, filepath.Join(root, filepath.FromSlash(g.Module)), g.Package, g.ID)},
		scratch: t.TempDir(),
		model:   raw,
	}
	var err error
	if c.work, err = c.dir("cwd"); err != nil {
		t.Fatal(err)
	}
	input, err := c.dir("input")
	if err != nil {
		t.Fatal(err)
	}
	c.g.Model = filepath.Join(input, filepath.Base(source))
	if err := os.WriteFile(c.g.Model, raw, 0o644); err != nil {
		t.Fatal(err)
	}
	return c
}

func checkCatalogExample(t *testing.T, c *checker) {
	t.Helper()
	id, idOK, err := c.stepValidate()
	if err != nil {
		t.Fatal(err)
	}
	if !idOK || len(c.findings) != 0 {
		t.Fatalf("validate failed:%s", listFindings(c.findings))
	}

	parent, err := c.dir("generate")
	if err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(parent, "out")
	r, err := c.runRO(c.g.Model, "generate", c.g.Model, out)
	if err != nil {
		t.Fatal(err)
	}
	if r.code != 0 {
		t.Fatalf("generate: exit %d, want 0 (stderr %s)", r.code, snippet(r.stderr))
	}
	got, ok := c.checkIdentity("generate.identity", r.stdout, c.model)
	if !ok || got != id {
		t.Fatalf("generate identity differs from validate:%s", listFindings(c.findings))
	}

	entries, err := os.ReadDir(parent)
	if err != nil {
		t.Fatal(err)
	}
	if len(entries) != 1 || entries[0].Name() != "out" || !entries[0].IsDir() {
		t.Fatal("generate did not create exactly one real OUT directory")
	}
	tree, err := readTree(out)
	if err != nil {
		t.Fatal(err)
	}
	for _, p := range sortedPaths(tree) {
		switch tree[p].kind {
		case 'l', 'o':
			c.add("generate.tree", "%s is not a regular file or directory", p)
		case 'd':
			nonempty := false
			for q := range tree {
				if strings.HasPrefix(q, p+"/") {
					nonempty = true
					break
				}
			}
			if !nonempty {
				c.add("generate.tree", "%s is an empty directory", p)
			}
		}
	}
	if err := c.stepManifestAndHeader(tree, id, idOK); err != nil {
		t.Fatal(err)
	}
	if err := c.stepCheckClean(out, tree, id, idOK); err != nil {
		t.Fatal(err)
	}
	if len(c.findings) != 0 {
		t.Fatalf("catalog example failed:%s", listFindings(c.findings))
	}
}

// The registry's JSON/profile checks alone would accept this model: it uses
// the same profile and an identifier of the correct shape, but references
// a missing node. The real CLI must catch the semantic refusal.
func TestCatalogExampleRejectsUnknownEndpoint(t *testing.T) {
	root, profiles, generators := catalogRegistries(t)
	const profile = "flowchart/v1"
	const example = "modeling/diagram/examples/flowchart-basic.json"
	var generator string
	for _, e := range profiles.Profiles {
		if e.Profile == profile {
			for _, p := range e.Examples {
				if p == example {
					generator = e.Generator
				}
			}
		}
	}
	g, ok := generators[generator]
	if !ok {
		t.Fatal("negative control example is not registered")
	}
	source := requireRegularFile(t, root, example)
	raw, err := os.ReadFile(source)
	if err != nil {
		t.Fatal(err)
	}
	var doc map[string]json.RawMessage
	if err := json.Unmarshal(raw, &doc); err != nil {
		t.Fatal(err)
	}
	var flows []map[string]json.RawMessage
	if err := json.Unmarshal(doc["flows"], &flows); err != nil {
		t.Fatal(err)
	}
	mutated := false
	for _, flow := range flows {
		if string(flow["id"]) == `"F01"` {
			flow["from"] = json.RawMessage(`"MissingNode"`)
			mutated = true
			break
		}
	}
	if !mutated {
		t.Fatal("negative control needs flow F01")
	}
	doc["flows"], err = json.Marshal(flows)
	if err != nil {
		t.Fatal(err)
	}
	bad, err := json.Marshal(doc)
	if err != nil {
		t.Fatal(err)
	}
	c := catalogChecker(t, root, g, profile, source, bad)
	parent, err := c.dir("refused")
	if err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(parent, "out")
	before := fingerprint(parent)
	for _, args := range [][]string{{"validate", c.g.Model}, {"generate", c.g.Model, out}} {
		r, err := c.runRO(c.g.Model, args...)
		if err != nil {
			t.Fatal(err)
		}
		if c.expectRefused("refuse.invalid-model", args[0], r, 2) &&
			!bytes.Contains(r.stderr, []byte(`flow "F01" names unknown source "MissingNode"`)) {
			c.add("refuse.invalid-model", "%s: no unknown-source diagnostic (stderr %s)", args[0], snippet(r.stderr))
		}
		if fingerprint(parent) != before {
			c.add("refuse.invalid-model", "%s wrote output", args[0])
		}
	}
	if len(c.findings) != 0 {
		t.Fatalf("semantic refusal control failed:%s", listFindings(c.findings))
	}
	if after, err := os.ReadFile(source); err != nil || !bytes.Equal(raw, after) {
		t.Fatalf("catalog model changed: %v", err)
	}
}
