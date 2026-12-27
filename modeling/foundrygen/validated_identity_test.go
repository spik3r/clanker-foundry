package foundrygen

import (
	"bytes"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
)

// Use the real generator with one disposable fault: validation reads the
// requested model, while generate and check both read a stale sibling. A
// separate control changes only the source digest returned by a staged check.
func staleProducerCheckout(t *testing.T) string {
	t.Helper()
	root := t.TempDir()
	repo := repoRoot(t)
	for _, p := range []string{"modeling/gencontract/generators.json", "modeling/jsonvalidator/go.mod"} {
		copyFile(t, filepath.Join(repo, p), filepath.Join(root, p))
	}
	const entry = "modeling/jsonvalidator/cmd/jsonvalidator/main.go"
	code := readFile(t, filepath.Join(repo, entry))
	const dispatch = "func dispatch(args []string) (line string, drift []string, err error) {"
	if strings.Count(code, dispatch) != 1 {
		t.Fatal("cannot inject the stale-model producer fixture")
	}
	code = strings.Replace(code, dispatch, dispatch+`
	if len(args) == 3 && filepath.Base(args[1]) == "reviewed.json" {
		args[1] = filepath.Join(filepath.Dir(args[1]), "stale.json")
	}`, 1)
	const checked = `		if len(drift) > 0 {
			return "", drift, nil
		}
		return l.identityLine(), nil, nil`
	if strings.Count(code, checked) != 1 {
		t.Fatal("cannot inject the staged-check identity fixture")
	}
	code = strings.Replace(code, checked, `		if len(drift) > 0 {
			return "", drift, nil
		}
		if filepath.Base(args[1]) == "check-only.json" {
			l, err = loadModel(filepath.Join(filepath.Dir(args[1]), "reformatted.json"))
			if err != nil {
				return "", nil, err
			}
		}
		return l.identityLine(), nil, nil`, 1)
	writeFile(t, filepath.Join(root, entry), code)
	return root
}

func TestValidatedIdentityRejectsStaleProducer(t *testing.T) {
	fault := staleProducerCheckout(t)
	const reviewed = `{"profile":"json-boolean/v1","root":{"type":"object","additionalProperties":false,"properties":[{"name":"reviewed","required":true,"schema":{"type":"boolean","const":true}}]}}`
	stale := strings.Replace(reviewed, `"const":true`, `"const":false`, 1)
	const target = "exports/published"
	makeProject := func(t *testing.T, outputs string) string {
		t.Helper()
		proj := t.TempDir()
		writeFile(t, filepath.Join(proj, ProjectFile), projectJSON(outputs))
		writeFile(t, filepath.Join(proj, "reviewed.json"), reviewed)
		writeFile(t, filepath.Join(proj, "stale.json"), stale)
		return proj
	}
	assertRejected := func(t *testing.T, proj, verb, phase string) {
		t.Helper()
		before := snapshot(t, proj)
		var stdout, stderr bytes.Buffer
		code := Run([]string{verb, "--project", proj, "--foundry", fault, "--unpinned"}, &stdout, &stderr)
		if code != exitFailure || stdout.Len() != 0 || !strings.Contains(stderr.String(),
			target+": jsonvalidator "+phase+" identity differs from validated model identity") {
			t.Errorf("%s: got code %d, stdout %q, stderr %q", verb, code, &stdout, &stderr)
		}
		if !sameSnapshot(before, snapshot(t, proj)) {
			t.Errorf("%s changed project bytes or mtimes", verb)
		}
	}

	t.Run("existing output passes the faulty check", func(t *testing.T) {
		proj := makeProject(t, out("jsonvalidator", "reviewed.json", target))
		writeFile(t, filepath.Join(proj, "reviewed.json"), stale)
		if code, _, stderr := runCLI(t, "generate", proj); code != exitOK {
			t.Fatalf("seed stale artifact: %d %s", code, stderr)
		}
		writeFile(t, filepath.Join(proj, "reviewed.json"), reviewed)
		consumeReviewedValidator(t, filepath.Join(proj, target), false)
		for _, verb := range []string{"check", "plan", "generate"} {
			assertRejected(t, proj, verb, "check")
		}
		if code, stdout, stderr := runCLI(t, "generate", proj); code != exitOK || !strings.HasPrefix(stdout, "regenerated "+target+" ") {
			t.Fatalf("stock regeneration: %d %q %q", code, stdout, stderr)
		}
		consumeReviewedValidator(t, filepath.Join(proj, target), true)
	})

	t.Run("fresh mismatch leaves an earlier output untouched", func(t *testing.T) {
		proj := makeProject(t, out("jsonvalidator", "reviewed.json", "earlier"))
		if code, _, stderr := runCLI(t, "generate", proj); code != exitOK {
			t.Fatalf("seed earlier artifact: %d %s", code, stderr)
		}
		flipByte(t, filepath.Join(proj, "earlier", "validator.ts"))
		writeFile(t, filepath.Join(proj, "control.json"), reviewed)
		writeFile(t, filepath.Join(proj, ProjectFile), projectJSON(
			out("jsonvalidator", "control.json", "earlier")+","+out("jsonvalidator", "reviewed.json", target)))
		assertRejected(t, proj, "generate", "generate")
		if _, err := os.Lstat(filepath.Join(proj, "exports")); !os.IsNotExist(err) {
			t.Errorf("refused generation created the destination parent: %v", err)
		}
		entries, err := os.ReadDir(proj)
		if err != nil {
			t.Fatal(err)
		}
		for _, entry := range entries {
			if strings.HasPrefix(entry.Name(), ".foundrygen-") {
				t.Errorf("refused generation left staging directory %s", entry.Name())
			}
		}
	})

	t.Run("stage check differs only in the source digest", func(t *testing.T) {
		proj := makeProject(t, out("jsonvalidator", "check-only.json", target))
		writeFile(t, filepath.Join(proj, "check-only.json"), reviewed)
		writeFile(t, filepath.Join(proj, "reformatted.json"), reviewed+"\n")
		assertRejected(t, proj, "generate", "staged check")
		if _, err := os.Lstat(filepath.Join(proj, "exports")); !os.IsNotExist(err) {
			t.Errorf("refused generation created the destination parent: %v", err)
		}
	})
}

// Exercise the actual generated predicate against literal acceptance cases in
// a separate module. The oracle does not derive expectations from the model.
func consumeReviewedValidator(t *testing.T, generated string, wantPass bool) {
	t.Helper()
	consumer := t.TempDir()
	copyFile(t, filepath.Join(generated, "validator.go"), filepath.Join(consumer, "validator.go"))
	writeFile(t, filepath.Join(consumer, "go.mod"), "module fictional-consumer\n\ngo 1.27.0\n")
	writeFile(t, filepath.Join(consumer, "acceptance_test.go"), `package validator
import "testing"
func TestReviewPolicy(t *testing.T) {
	if !Validate(map[string]any{"reviewed": true}) || Validate(map[string]any{"reviewed": false}) {
		t.Fatal("review policy: accept only reviewed records")
	}
}
`)
	cmd := exec.CommandContext(t.Context(), "go", "test", "-count=1", "./...")
	cmd.Dir = consumer
	cmd.Env = append(os.Environ(), "GOFLAGS=-mod=readonly", "GOWORK=off")
	result, err := cmd.CombinedOutput()
	if wantPass && err != nil || !wantPass && (err == nil || !bytes.Contains(result, []byte("review policy: accept only reviewed records"))) {
		t.Fatalf("consumer want pass %t: %v\n%s", wantPass, err, result)
	}
}
