package operatorcli_test

import (
	"bytes"
	"encoding/json"
	"strings"
	"testing"

	"github.com/spik3r/clanker-foundry/modeling/lifecycle/canonical"
	"github.com/spik3r/clanker-foundry/modeling/lifecycle/jsonformat"
	"github.com/spik3r/clanker-foundry/modeling/lifecycle/modelpatch"
	"github.com/spik3r/clanker-foundry/modeling/lifecycle/proposalreplay"
)

// A valid model edit must not inherit the evidence reviewed for the previous
// candidate. The separate stale-suite vector changes the manifest instead.
func TestChangeCompiledExecuteRefusesEditedModelWithUnchangedEvidence(t *testing.T) {
	const (
		reviewedSuiteSHA256    = "e16d2e9e2d0f783aed21f48cea427b781d3607346f5ac517afebc4a5651d7df3"
		reviewedManifestSHA256 = "f81cbc051487158915a57b204b93cc9a179edc3e0850505fc090de2a7467a2c0"
	)
	q := changeFixture(t)
	const courier, relay = `"value":"Courier"`, `"value":"Relay"`
	if strings.Count(q.PatchRequest, courier) != 1 {
		t.Fatal("frozen patch no longer has one Courier actor guard")
	}
	q.PatchRequest = strings.Replace(q.PatchRequest, courier, relay, 1)

	patched, err := modelpatch.Execute([]byte(q.PatchRequest))
	if err != nil {
		t.Fatal("edited patch is invalid", err)
	}
	var plan struct {
		AfterDigest string
		After       json.RawMessage
	}
	if err := json.Unmarshal(patched, &plan); err != nil {
		t.Fatal(err)
	}
	edited, err := jsonformat.Decode(plan.After)
	if err != nil {
		t.Fatal("edited candidate model is invalid", err)
	}
	digest, err := canonical.Digest(edited)
	if err != nil || digest != plan.AfterDigest || digest == changeDigest {
		t.Fatal("edited candidate digest", digest, plan.AfterDigest, err)
	}
	if !bytes.Contains(plan.After, []byte(`{"string":"Relay"}`)) || bytes.Contains(plan.After, []byte("Courier")) {
		t.Fatal("edited candidate does not carry the Relay guard")
	}
	q.ExpectedCandidateDigest = plan.AfterDigest

	input, err := json.Marshal(q)
	if err != nil {
		t.Fatal(err)
	}
	sent := changeDecode(t, input)
	if changeHash([]byte(sent.CandidateSuite)) != reviewedSuiteSHA256 || changeHash([]byte(sent.CandidateManifest)) != reviewedManifestSHA256 {
		t.Fatal("reviewed suite or manifest bytes changed")
	}

	root, bins := changeBinaries(t)
	nativeCode, nativeOut, nativeDiag := binaryResult(t, root, bins["modelchangerehearsal"], []string{"execute"}, input, false)
	code, out, diag := binaryResult(t, root, bins["foundry"], []string{"change", "execute"}, input, false)
	if code != 1 || nativeCode != 1 || diag != "" || nativeDiag != "" || !bytes.Equal(out, nativeOut) {
		t.Fatalf("stale model parity: native=%d foundry=%d diagnostic=%q/%q", nativeCode, code, nativeDiag, diag)
	}

	// "check" on both sides also asserts no compilation, replay or start.
	r := assertChangeReport(t, input, out, "execute", "stale", "check", "check")
	var baseline, candidate proposalreplay.Receipt
	if err := json.Unmarshal([]byte(r.Baseline.ReceiptJSON), &baseline); err != nil {
		t.Fatal(err)
	}
	if err := json.Unmarshal([]byte(r.Candidate.ReceiptJSON), &candidate); err != nil {
		t.Fatal(err)
	}
	if baseline.Outcome != "checked" || candidate.Outcome != "stale" {
		t.Fatal("staleness is not confined to the candidate", baseline.Outcome, candidate.Outcome)
	}
	p := candidate.Preflight
	if p.ModelBinding != "stale" || p.SuiteBinding != "current" || p.SuiteModelBinding != "current" || p.RunnerBinding != "current" {
		t.Fatal("candidate bindings", p.ModelBinding, p.SuiteBinding, p.SuiteModelBinding, p.RunnerBinding)
	}
	if p.DeclaredModelDigest != changeDigest || p.CurrentModelDigest != plan.AfterDigest || p.ObservedSuiteSHA256 != reviewedSuiteSHA256 || p.ManifestSHA256 != reviewedManifestSHA256 {
		t.Fatal("candidate receipt does not bind the edited model to the reviewed evidence")
	}
}
