package gencontract

import (
	"bytes"
	"encoding/json"
	"encoding/xml"
	"fmt"
	"os"
	"path/filepath"
	"reflect"
	"slices"
	"strings"
	"testing"
)

const sequenceSVGNS = "http://www.w3.org/2000/svg"

type visibleSequenceGroup struct {
	Class string
	Kind  string
	Text  map[string]string
}

type visibleSequence struct {
	Title  string
	Groups map[string]visibleSequenceGroup
}

func visibleGroup(class, kind, labelClass, label string) visibleSequenceGroup {
	return visibleSequenceGroup{Class: class, Kind: kind, Text: map[string]string{labelClass: label}}
}

func visibleFrame(kind, label string) visibleSequenceGroup {
	return visibleSequenceGroup{"frame-group", kind, map[string]string{
		"frame-kind": kind, "frame-label": "[" + label + "]",
	}}
}

// Read original model labels independently of the layout/rendering functions.
// The only shortened labels in the two stock examples are the three reviewed
// literal Retry strings below; a changed source needs a fresh review.
func sourceSequenceLabels(raw []byte) (visibleSequence, error) {
	var model struct {
		Profile                     string `json:"profileVersion"`
		ID                          string
		Title                       string
		Participants, Steps, Groups []struct{ ID, Kind, Label string }
	}
	if err := json.Unmarshal(raw, &model); err != nil {
		return visibleSequence{}, err
	}
	out := visibleSequence{Title: model.Title, Groups: map[string]visibleSequenceGroup{}}
	if model.Profile != "sequence-diagram/v1" {
		return out, fmt.Errorf("unexpected profile %q", model.Profile)
	}
	shortened := map[string][2]string{
		"T1":    {"Upload the photo with the signed request and a content checksum", "Upload the photo with the signed reques…"},
		"T10":   {"Alert when the queue is older than one hour", "Alert when the queue is older than one …"},
		"Retry": {"up to 3 attempts while storage answers 5xx", "up to 3 attempts while storage answers …"},
	}
	seenShortened := map[string]bool{}
	label := func(id, value string) (string, error) {
		if model.ID == "RetryUpload" {
			if literal, ok := shortened[id]; ok {
				if value != literal[0] {
					return "", fmt.Errorf("reviewed truncated source label %s changed", id)
				}
				seenShortened[id] = true
				return literal[1], nil
			}
		}
		return value, nil
	}
	add := func(id string, group visibleSequenceGroup) error {
		if _, exists := out.Groups[id]; id == "" || exists {
			return fmt.Errorf("duplicate or empty model group %q", id)
		}
		out.Groups[id] = group
		return nil
	}
	for _, p := range model.Participants {
		if err := add(p.ID, visibleGroup("participant-group", p.Kind, "head-label", p.Label)); err != nil {
			return out, err
		}
	}
	for _, step := range model.Steps {
		text, err := label(step.ID, step.Label)
		if err != nil {
			return out, err
		}
		switch step.Kind {
		case "message":
			err = add(step.ID, visibleGroup("message-group", step.Kind, "msg-label", text))
		case "note":
			err = add(step.ID, visibleGroup("note-group", step.Kind, "note-label", text))
		default:
			return out, fmt.Errorf("unexpected step kind %q", step.Kind)
		}
		if err != nil {
			return out, err
		}
	}
	for _, group := range model.Groups {
		text, err := label(group.ID, group.Label)
		if err != nil {
			return out, err
		}
		if err := add(group.ID, visibleFrame(group.Kind, text)); err != nil {
			return out, err
		}
	}
	if model.ID == "RetryUpload" && len(seenShortened) != len(shortened) {
		return out, fmt.Errorf("missing reviewed truncated Retry labels")
	}
	return out, nil
}

// Freeze independent visible labels of the reviewed Checkout story; no label
// expectation is derived from generated SVG or a layout helper.
func literalCheckoutLabels() visibleSequence {
	return visibleSequence{Title: "Checkout", Groups: map[string]visibleSequenceGroup{
		"User": visibleGroup("participant-group", "actor", "head-label", "Customer"),
		"Web":  visibleGroup("participant-group", "participant", "head-label", "Web app"),
		"Pay":  visibleGroup("participant-group", "participant", "head-label", "Payment service"),
		"S1":   visibleGroup("message-group", "message", "msg-label", "Place order"),
		"S2":   visibleGroup("message-group", "message", "msg-label", "Charge card"),
		"S3":   visibleGroup("message-group", "message", "msg-label", "Charged"),
		"S4":   visibleGroup("note-group", "note", "note-label", "Order is now confirmed"),
		"S5":   visibleGroup("message-group", "message", "msg-label", "Record order"),
		"S6":   visibleGroup("note-group", "note", "note-label", "Receipt is sent after the payment service confirms the charge"),
		"S7":   visibleGroup("message-group", "message", "msg-label", "Show receipt"),
		"G1":   visibleFrame("alt", "card accepted"),
	}}
}

type sequenceSVGElement struct {
	XMLName  xml.Name
	Attrs    []xml.Attr           `xml:",any,attr"`
	Text     string               `xml:",chardata"`
	Children []sequenceSVGElement `xml:",any"`
}

func sequenceSVGName(local string) xml.Name {
	return xml.Name{Space: sequenceSVGNS, Local: local}
}

func sequenceAttr(element sequenceSVGElement, name string) string {
	for _, attr := range element.Attrs {
		if attr.Name == (xml.Name{Local: name}) {
			return attr.Value
		}
	}
	return ""
}

func sequenceText(element sequenceSVGElement, wrapped bool) (string, error) {
	if !wrapped {
		if len(element.Children) != 0 {
			return "", fmt.Errorf("unexpected nested text in unwrapped label")
		}
		return element.Text, nil
	}
	if strings.TrimSpace(element.Text) != "" || len(element.Children) == 0 {
		return "", fmt.Errorf("wrapped label must consist of native tspans")
	}
	lines := []string{}
	for _, span := range element.Children {
		if span.XMLName != sequenceSVGName("tspan") || len(span.Children) != 0 || span.Text == "" {
			return "", fmt.Errorf("unexpected wrapped label node %v", span.XMLName)
		}
		lines = append(lines, span.Text)
	}
	// Line wrapping is presentation, not an alteration of visible words.
	return strings.Join(lines, " "), nil
}

// Parent ownership of visible text must not be inferred from the SVG data
// attributes or from the layout boxes. Reject unexpected nested text too.
func checkSequenceTextPlacement(element sequenceSVGElement, parent, grandparent xml.Name) error {
	switch element.XMLName.Local {
	case "g":
		if element.XMLName != sequenceSVGName("g") || parent != sequenceSVGName("svg") {
			return fmt.Errorf("unexpected group placement")
		}
	case "text":
		if element.XMLName != sequenceSVGName("text") ||
			(parent != sequenceSVGName("svg") && !(parent == sequenceSVGName("g") && grandparent == sequenceSVGName("svg"))) {
			return fmt.Errorf("unexpected visible text placement")
		}
	case "tspan":
		if element.XMLName != sequenceSVGName("tspan") || parent != sequenceSVGName("text") || grandparent != sequenceSVGName("g") {
			return fmt.Errorf("unexpected tspan placement")
		}
	}
	for _, child := range element.Children {
		if err := checkSequenceTextPlacement(child, element.XMLName, parent); err != nil {
			return err
		}
	}
	return nil
}

func renderedSequenceLabels(raw []byte) (visibleSequence, error) {
	out := visibleSequence{Groups: map[string]visibleSequenceGroup{}}
	var root sequenceSVGElement
	if err := xml.Unmarshal(raw, &root); err != nil {
		return out, err
	}
	if root.XMLName != sequenceSVGName("svg") {
		return out, fmt.Errorf("unexpected SVG root %v", root.XMLName)
	}
	if err := checkSequenceTextPlacement(root, xml.Name{}, xml.Name{}); err != nil {
		return out, err
	}
	var title, accessibleTitle []string
	for _, element := range root.Children {
		switch element.XMLName {
		case sequenceSVGName("title"):
			if len(element.Children) != 0 {
				return out, fmt.Errorf("unexpected nested title content")
			}
			accessibleTitle = append(accessibleTitle, element.Text)
		case sequenceSVGName("text"):
			if sequenceAttr(element, "class") != "title" {
				return out, fmt.Errorf("unexpected unowned root text")
			}
			value, err := sequenceText(element, false)
			if err != nil {
				return out, err
			}
			title = append(title, value)
		case sequenceSVGName("g"):
			id := sequenceAttr(element, "data-id")
			class := sequenceAttr(element, "class")
			kind := sequenceAttr(element, "data-kind")
			if _, exists := out.Groups[id]; id == "" || exists {
				return out, fmt.Errorf("duplicate or empty visible group %q", id)
			}
			var classes []string
			switch class {
			case "participant-group":
				classes = []string{"head-label"}
			case "message-group":
				classes = []string{"msg-label"}
			case "note-group":
				classes = []string{"note-label"}
			case "frame-group":
				classes = []string{"frame-kind", "frame-label"}
			default:
				return out, fmt.Errorf("unexpected visible group class %q", class)
			}
			group := visibleSequenceGroup{Class: class, Kind: kind, Text: map[string]string{}}
			for _, child := range element.Children {
				if child.XMLName != sequenceSVGName("text") {
					continue
				}
				textClass := sequenceAttr(child, "class")
				if _, exists := group.Text[textClass]; exists || !slices.Contains(classes, textClass) {
					return out, fmt.Errorf("duplicate or unexpected text class %q on %s", textClass, id)
				}
				value, err := sequenceText(child, class == "participant-group" || class == "note-group")
				if err != nil {
					return out, fmt.Errorf("%s: %w", id, err)
				}
				group.Text[textClass] = value
			}
			if len(group.Text) != len(classes) {
				return out, fmt.Errorf("missing visible text on %s", id)
			}
			out.Groups[id] = group
		}
	}
	if len(title) != 1 || len(accessibleTitle) != 1 || title[0] != accessibleTitle[0] {
		return out, fmt.Errorf("expected matching single visible and accessible titles")
	}
	out.Title = title[0]
	return out, nil
}

func compareSequenceLabels(raw []byte, want visibleSequence) error {
	got, err := renderedSequenceLabels(raw)
	if err != nil {
		return err
	}
	if got.Title != want.Title || len(got.Groups) != len(want.Groups) {
		return fmt.Errorf("sequence title or visible group inventory differs")
	}
	for id, expected := range want.Groups {
		if group, ok := got.Groups[id]; !ok || !reflect.DeepEqual(group, expected) {
			return fmt.Errorf("visible label %s: got %+v, want %+v", id, group, expected)
		}
	}
	return nil
}

func mutateSequenceText(t *testing.T, raw []byte, a, b string, swap bool) []byte {
	t.Helper()
	first, second := []byte(a), []byte(b)
	wantSecond := 0
	if swap {
		wantSecond = 1
	}
	if a == b || bytes.Count(raw, first) != 1 || bytes.Count(raw, second) != wantSecond {
		t.Fatal("visible-text mutation requires unique reviewed spans")
	}
	if !swap {
		return bytes.Replace(raw, first, second, 1)
	}
	marker := []byte("\x00swap\x00")
	if bytes.Contains(raw, marker) {
		t.Fatal("unexpected scratch swap sentinel")
	}
	mutated := bytes.Replace(raw, first, marker, 1)
	mutated = bytes.Replace(mutated, second, first, 1)
	return bytes.Replace(mutated, marker, second, 1)
}

func assertSequenceTextControls(t *testing.T, c *checker, tree map[string]entry, want visibleSequence) {
	t.Helper()
	raw := tree["diagram.svg"].data
	for _, tc := range []struct {
		name, a, b, diagnostic string
		swap                   bool
	}{
		{"participant", ">Customer</tspan>", ">Web app</tspan>", "visible label", true},
		{"message", ">Place order</text>", ">Charge card</text>", "visible label", true},
		{"frame", ">[card accepted]</text>", ">[card declined]</text>", "visible label G1", false},
		{"note", ">confirmed</tspan>", ">cancelled</tspan>", "visible label S4", false},
	} {
		t.Run(tc.name, func(t *testing.T) {
			mutated := mutateSequenceText(t, raw, tc.a, tc.b, tc.swap)
			if bytes.Equal(mutated, raw) || !bytes.Equal(mutateSequenceText(t, mutated, tc.b, tc.a, tc.swap), raw) {
				t.Fatal("visible-text mutation must be reversible")
			}
			if err := compareSequenceLabels(mutated, want); err == nil || !strings.Contains(err.Error(), tc.diagnostic) {
				t.Fatalf("same visible label oracle did not reject mutation: %v", err)
			}
			// The ordinary drift check still catches changed artifact bytes;
			// semantic review catches an emitter that consistently draws wrong labels.
			out, err := c.freshCopy(tree)
			if err != nil {
				t.Fatal(err)
			}
			if err := os.WriteFile(filepath.Join(out, "diagram.svg"), mutated, 0o644); err != nil {
				t.Fatal(err)
			}
			before, err := readTree(out)
			if err != nil {
				t.Fatal(err)
			}
			r, err := c.runRO(c.g.Model, "check", c.g.Model, out)
			if err != nil || r.code != 3 || !bytes.Contains(r.stderr, []byte("diagram.svg")) {
				t.Fatalf("mutated artifact should report drift: exit %d, %s, %v", r.code, snippet(r.stderr), err)
			}
			after, err := readTree(out)
			if err != nil || len(treeDiff(before, after)) != 0 {
				t.Fatalf("check modified mutant output: %v", err)
			}
		})
	}
	if err := compareSequenceLabels(raw, want); err != nil {
		t.Fatalf("pristine original changed: %v", err)
	}
}

func TestSequenceGeneratedVisibleLabels(t *testing.T) {
	root, profiles, generators := catalogRegistries(t)
	const profile = "sequence-diagram/v1"
	var registered profileEntry
	for _, p := range profiles.Profiles {
		if p.Profile == profile {
			registered = p
		}
	}
	g, ok := generators[registered.Generator]
	if !ok {
		t.Fatal("sequence profile has no registered generator")
	}
	for _, name := range []string{"checkout", "retry"} {
		t.Run(name, func(t *testing.T) {
			example := "modeling/diagram/examples/" + name + "-sequence.json"
			if !slices.Contains(registered.Examples, example) {
				t.Fatalf("missing registered stock example %q", example)
			}
			source := requireRegularFile(t, root, example)
			raw, err := os.ReadFile(source)
			if err != nil {
				t.Fatal(err)
			}
			want, err := sourceSequenceLabels(raw)
			if err != nil {
				t.Fatal(err)
			}
			if name == "checkout" && !reflect.DeepEqual(want, literalCheckoutLabels()) {
				t.Fatalf("source oracle disagrees with reviewed Checkout literals")
			}
			c := catalogChecker(t, root, g, profile, source, raw)
			id, idOK, err := c.stepValidate()
			if err != nil || !idOK || len(c.findings) != 0 {
				t.Fatalf("real CLI validate failed: %v%s", err, listFindings(c.findings))
			}
			parent, err := c.dir("sequence")
			if err != nil {
				t.Fatal(err)
			}
			out := filepath.Join(parent, "out")
			r, err := c.runRO(c.g.Model, "generate", c.g.Model, out)
			if err != nil || r.code != 0 {
				t.Fatalf("real CLI generate failed: %v exit %d (%s)", err, r.code, snippet(r.stderr))
			}
			if got, ok := c.checkIdentity("generate.identity", r.stdout, raw); !ok || got != id {
				t.Fatalf("generate identity differs:%s", listFindings(c.findings))
			}
			tree, err := readTree(out)
			if err != nil {
				t.Fatal(err)
			}
			if err := c.stepManifestAndHeader(tree, id, idOK); err != nil {
				t.Fatal(err)
			}
			if err := c.stepCheckClean(out, tree, id, idOK); err != nil {
				t.Fatal(err)
			}
			svg, ok := tree["diagram.svg"]
			if !ok || svg.kind != 'f' {
				t.Fatal("missing generated native sequence SVG")
			}
			if err := compareSequenceLabels(svg.data, want); err != nil {
				t.Fatal(err)
			}
			if name == "checkout" {
				if err := compareSequenceLabels(svg.data, literalCheckoutLabels()); err != nil {
					t.Fatal(err)
				}
				assertSequenceTextControls(t, c, tree, want)
			}
			if after, err := readTree(out); err != nil || len(treeDiff(tree, after)) != 0 {
				t.Fatalf("pristine generated output changed: %v", err)
			}
			if after, err := os.ReadFile(source); err != nil || !bytes.Equal(raw, after) {
				t.Fatalf("source model changed: %v", err)
			}
			if len(c.findings) != 0 {
				t.Fatalf("CLI contract failed:%s", listFindings(c.findings))
			}
		})
	}
}
