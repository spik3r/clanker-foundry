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

const bpmnModelNS = "http://www.omg.org/spec/BPMN/20100524/MODEL"

// Reference sets are sorted after checking multiplicity. The empty sets of
// start/end nodes and empty lanes are retained, not filtered out.
type semanticNode struct {
	Kind string
	In   []string
	Out  []string
}

type semanticFlow struct {
	From string
	To   string
}

type processSemantics struct {
	Lanes map[string][]string
	Nodes map[string]semanticNode
	Flows map[string]semanticFlow
}

func emptyProcessSemantics() processSemantics {
	return processSemantics{
		Lanes: map[string][]string{},
		Nodes: map[string]semanticNode{},
		Flows: map[string]semanticFlow{},
	}
}

func sortProcessReferences(g processSemantics) {
	for _, refs := range g.Lanes {
		slices.Sort(refs)
	}
	for _, node := range g.Nodes {
		slices.Sort(node.In)
		slices.Sort(node.Out)
	}
}

var bpmnKind = map[string]string{
	"start": "startEvent", "end": "endEvent", "task": "task",
	"exclusive": "exclusiveGateway", "parallel": "parallelGateway",
}

func isBPMNFlowNode(tag string) bool {
	for _, kind := range bpmnKind {
		if tag == kind {
			return true
		}
	}
	return false
}

// Derive reference relationships from the original model bytes, independently
// of the generated canonical model, BPMN renderer, and SVG layout.
func sourceProcessSemantics(raw []byte) (processSemantics, error) {
	var model struct {
		Profile string `json:"profileVersion"`
		Lanes   []struct{ ID string }
		Nodes   []struct{ ID, Kind, Lane string }
		Flows   []struct{ ID, From, To string }
	}
	g := emptyProcessSemantics()
	if err := json.Unmarshal(raw, &model); err != nil {
		return g, err
	}
	if model.Profile != "process-diagram/v1" {
		return g, fmt.Errorf("unexpected model profile %q", model.Profile)
	}
	for _, lane := range model.Lanes {
		if _, exists := g.Lanes[lane.ID]; lane.ID == "" || exists {
			return g, fmt.Errorf("duplicate or empty lane %q", lane.ID)
		}
		g.Lanes[lane.ID] = nil
	}
	for _, n := range model.Nodes {
		kind, known := bpmnKind[n.Kind]
		if _, exists := g.Nodes[n.ID]; n.ID == "" || exists || !known {
			return g, fmt.Errorf("duplicate, empty or unknown node %q (%s)", n.ID, n.Kind)
		}
		if _, exists := g.Lanes[n.Lane]; !exists {
			return g, fmt.Errorf("unknown lane %q for node %q", n.Lane, n.ID)
		}
		g.Lanes[n.Lane] = append(g.Lanes[n.Lane], n.ID)
		g.Nodes[n.ID] = semanticNode{Kind: kind}
	}
	for _, f := range model.Flows {
		if _, exists := g.Flows[f.ID]; f.ID == "" || exists {
			return g, fmt.Errorf("duplicate or empty flow %q", f.ID)
		}
		from, fromOK := g.Nodes[f.From]
		to, toOK := g.Nodes[f.To]
		if !fromOK || !toOK {
			return g, fmt.Errorf("unknown endpoint for flow %q", f.ID)
		}
		from.Out = append(from.Out, f.ID)
		g.Nodes[f.From] = from
		// Read again so self-loops retain their outgoing reference too.
		to = g.Nodes[f.To]
		to.In = append(to.In, f.ID)
		g.Nodes[f.To] = to
		g.Flows[f.ID] = semanticFlow{From: f.From, To: f.To}
	}
	sortProcessReferences(g)
	return g, nil
}

// A small native XML tree retains the actual namespace and immediate parent
// of every semantic element; a flat collection of matching ID strings cannot
// distinguish a valid reference attached to the wrong node or lane.
type semanticXML struct {
	XMLName  xml.Name
	Attrs    []xml.Attr    `xml:",any,attr"`
	Text     string        `xml:",chardata"`
	Children []semanticXML `xml:",any"`
}

func bpmnName(local string) xml.Name {
	return xml.Name{Space: bpmnModelNS, Local: local}
}

func semanticAttr(element semanticXML, name string) string {
	for _, attr := range element.Attrs {
		if attr.Name == (xml.Name{Local: name}) {
			return attr.Value
		}
	}
	return ""
}

// Reject semantic lookalikes in another namespace or at an unexpected depth.
// Diagram interchange geometry has its own namespace and existing checks.
func semanticPlacement(element semanticXML, parent xml.Name) error {
	tag := element.XMLName.Local
	var want string
	switch tag {
	case "process":
		want = "definitions"
	case "laneSet", "sequenceFlow":
		want = "process"
	case "lane":
		want = "laneSet"
	case "flowNodeRef":
		want = "lane"
	case "incoming", "outgoing":
		if element.XMLName.Space != bpmnModelNS || parent.Space != bpmnModelNS || !isBPMNFlowNode(parent.Local) {
			return fmt.Errorf("wrong namespace or parent for %s under %v", tag, parent)
		}
	case "startEvent", "endEvent", "task", "exclusiveGateway", "parallelGateway":
		want = "process"
	}
	if want != "" && (element.XMLName.Space != bpmnModelNS || parent != bpmnName(want)) {
		return fmt.Errorf("wrong namespace or parent for %s under %v", tag, parent)
	}
	for _, child := range element.Children {
		if err := semanticPlacement(child, element.XMLName); err != nil {
			return err
		}
	}
	return nil
}

func addSemanticReference(refs []string, element semanticXML) ([]string, error) {
	ref := strings.TrimSpace(element.Text)
	if ref == "" || len(element.Children) != 0 || slices.Contains(refs, ref) {
		return nil, fmt.Errorf("empty, nested or duplicate %s reference %q", element.XMLName.Local, ref)
	}
	return append(refs, ref), nil
}

func emittedProcessSemantics(raw []byte) (processSemantics, error) {
	g := emptyProcessSemantics()
	var root semanticXML
	if err := xml.Unmarshal(raw, &root); err != nil {
		return g, err
	}
	if root.XMLName != bpmnName("definitions") {
		return g, fmt.Errorf("unexpected BPMN root %v", root.XMLName)
	}
	if err := semanticPlacement(root, xml.Name{}); err != nil {
		return g, err
	}
	processes, laneSets := 0, 0
	for _, process := range root.Children {
		if process.XMLName != bpmnName("process") {
			continue
		}
		processes++
		for _, element := range process.Children {
			id := semanticAttr(element, "id")
			switch tag := element.XMLName.Local; {
			case element.XMLName == bpmnName("laneSet"):
				laneSets++
				for _, lane := range element.Children {
					id := semanticAttr(lane, "id")
					if _, exists := g.Lanes[id]; lane.XMLName != bpmnName("lane") || id == "" || exists {
						return g, fmt.Errorf("invalid or duplicate lane %q", id)
					}
					var refs []string
					for _, child := range lane.Children {
						if child.XMLName != bpmnName("flowNodeRef") {
							return g, fmt.Errorf("unexpected lane child %v", child.XMLName)
						}
						var err error
						refs, err = addSemanticReference(refs, child)
						if err != nil {
							return g, fmt.Errorf("lane %s: %w", id, err)
						}
					}
					g.Lanes[id] = refs
				}
			case element.XMLName.Space == bpmnModelNS && isBPMNFlowNode(tag):
				if _, exists := g.Nodes[id]; id == "" || exists {
					return g, fmt.Errorf("invalid or duplicate flow node %q", id)
				}
				refs := semanticNode{Kind: tag}
				for _, child := range element.Children {
					var err error
					switch child.XMLName {
					case bpmnName("incoming"):
						refs.In, err = addSemanticReference(refs.In, child)
					case bpmnName("outgoing"):
						refs.Out, err = addSemanticReference(refs.Out, child)
					default:
						return g, fmt.Errorf("unexpected flow-node child %v", child.XMLName)
					}
					if err != nil {
						return g, fmt.Errorf("node %s: %w", id, err)
					}
				}
				g.Nodes[id] = refs
			case element.XMLName == bpmnName("sequenceFlow"):
				if _, exists := g.Flows[id]; id == "" || exists {
					return g, fmt.Errorf("invalid or duplicate flow %q", id)
				}
				g.Flows[id] = semanticFlow{From: semanticAttr(element, "sourceRef"), To: semanticAttr(element, "targetRef")}
			default:
				return g, fmt.Errorf("unexpected process child %v", element.XMLName)
			}
		}
	}
	if processes != 1 || laneSets != 1 {
		return g, fmt.Errorf("expected one process and lane set, got %d/%d", processes, laneSets)
	}
	sortProcessReferences(g)
	return g, nil
}

func compareProcessSemantics(raw []byte, want processSemantics) error {
	got, err := emittedProcessSemantics(raw)
	if err != nil {
		return err
	}
	if !reflect.DeepEqual(got.Lanes, want.Lanes) {
		return fmt.Errorf("lane membership: got %v, want %v", got.Lanes, want.Lanes)
	}
	if !reflect.DeepEqual(got.Nodes, want.Nodes) {
		return fmt.Errorf("node adjacency: got %v, want %v", got.Nodes, want.Nodes)
	}
	if !reflect.DeepEqual(got.Flows, want.Flows) {
		return fmt.Errorf("flow endpoints: got %v, want %v", got.Flows, want.Flows)
	}
	return nil
}

// Literal Order example relationships reviewed independently of the source
// decoder and the generator. Random order of XML siblings is not semantic.
func literalOrderSemantics() processSemantics {
	return processSemantics{
		Lanes: map[string][]string{
			"Sales":     {"Done", "Reject", "Start"},
			"Warehouse": {"Check", "InStock", "Ship"},
		},
		Nodes: map[string]semanticNode{
			"Start":   {Kind: "startEvent", Out: []string{"F1"}},
			"Check":   {Kind: "task", In: []string{"F1"}, Out: []string{"F2"}},
			"InStock": {Kind: "exclusiveGateway", In: []string{"F2"}, Out: []string{"F3", "F4"}},
			"Ship":    {Kind: "task", In: []string{"F3"}, Out: []string{"F5"}},
			"Reject":  {Kind: "task", In: []string{"F4"}, Out: []string{"F6"}},
			"Done":    {Kind: "endEvent", In: []string{"F5", "F6"}},
		},
		Flows: map[string]semanticFlow{
			"F1": {"Start", "Check"}, "F2": {"Check", "InStock"}, "F3": {"InStock", "Ship"},
			"F4": {"InStock", "Reject"}, "F5": {"Ship", "Done"}, "F6": {"Reject", "Done"},
		},
	}
}

// Unique exact ref text spans only; swapping them a second time must restore
// every byte, including sequenceFlow endpoints and DI geometry.
func swapBPMNReferences(t *testing.T, raw []byte, a, b string) []byte {
	t.Helper()
	first, second := []byte(a), []byte(b)
	if a == b || bytes.Count(raw, first) != 1 || bytes.Count(raw, second) != 1 {
		t.Fatal("reference mutation requires two unique spans")
	}
	i, j := bytes.Index(raw, first), bytes.Index(raw, second)
	if i > j {
		i, j = j, i
		first, second = second, first
	}
	mutated := make([]byte, 0, len(raw))
	mutated = append(mutated, raw[:i]...)
	mutated = append(mutated, second...)
	mutated = append(mutated, raw[i+len(first):j]...)
	mutated = append(mutated, first...)
	return append(mutated, raw[j+len(second):]...)
}

func assertBPMNMutationControls(t *testing.T, c *checker, tree map[string]entry, want processSemantics) {
	t.Helper()
	raw := tree["diagram.bpmn"].data
	for _, tc := range []struct{ name, a, b, diagnostic string }{
		{"lane", "<flowNodeRef>Check</flowNodeRef>", "<flowNodeRef>Reject</flowNodeRef>", "lane membership"},
		{"incoming", "<incoming>F1</incoming>", "<incoming>F2</incoming>", "node adjacency"},
		{"outgoing", "<outgoing>F1</outgoing>", "<outgoing>F2</outgoing>", "node adjacency"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			mutated := swapBPMNReferences(t, raw, tc.a, tc.b)
			if bytes.Equal(mutated, raw) || !bytes.Equal(swapBPMNReferences(t, mutated, tc.a, tc.b), raw) {
				t.Fatal("mutation must be a reversible two-reference swap")
			}
			if err := compareProcessSemantics(mutated, want); err == nil || !strings.Contains(err.Error(), tc.diagnostic) {
				t.Fatalf("same semantic oracle did not reject wrong parent: %v", err)
			}
			// Ordinary byte drift detection still works. The independent
			// semantic check matters when the emitter itself is wrong and
			// its own byte comparison could reproduce that same mistake.
			out, err := c.freshCopy(tree)
			if err != nil {
				t.Fatal(err)
			}
			if err := os.WriteFile(filepath.Join(out, "diagram.bpmn"), mutated, 0o644); err != nil {
				t.Fatal(err)
			}
			before, err := readTree(out)
			if err != nil {
				t.Fatal(err)
			}
			r, err := c.runRO(c.g.Model, "check", c.g.Model, out)
			if err != nil || r.code != 3 || !bytes.Contains(r.stderr, []byte("diagram.bpmn")) {
				t.Fatalf("mutated artifact should report ordinary drift: exit %d, %s, %v", r.code, snippet(r.stderr), err)
			}
			after, err := readTree(out)
			if err != nil || len(treeDiff(before, after)) != 0 {
				t.Fatalf("check modified mutated output tree: %v", err)
			}
		})
	}
	// Also prove the oracle does not silently deduplicate, filter missing
	// references, or accept a same-local-name element in another namespace.
	for _, tc := range []struct{ name, replacement, diagnostic string }{
		{"duplicate", "<incoming>F1</incoming><incoming>F1</incoming>", "duplicate"},
		{"missing", "", "node adjacency"},
		{"extra", "<incoming>F1</incoming><incoming>F2</incoming>", "node adjacency"},
		{"foreign namespace", `<incoming xmlns="urn:other">F1</incoming>`, "namespace or parent"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			needle := []byte("<incoming>F1</incoming>")
			if bytes.Count(raw, needle) != 1 {
				t.Fatal("missing unique reference control")
			}
			mutated := bytes.Replace(raw, needle, []byte(tc.replacement), 1)
			if err := compareProcessSemantics(mutated, want); err == nil || !strings.Contains(err.Error(), tc.diagnostic) {
				t.Fatalf("semantic multiplicity/namespace control not rejected: %v", err)
			}
		})
	}
	if err := compareProcessSemantics(raw, want); err != nil {
		t.Fatalf("pristine original changed: %v", err)
	}
}

func TestBPMNGeneratedParentReferences(t *testing.T) {
	root, profiles, generators := catalogRegistries(t)
	const profile = "process-diagram/v1"
	var registered profileEntry
	for _, p := range profiles.Profiles {
		if p.Profile == profile {
			registered = p
		}
	}
	g, ok := generators[registered.Generator]
	if !ok {
		t.Fatal("process profile has no registered generator")
	}
	for _, name := range []string{"order", "parallel", "rework"} {
		t.Run(name, func(t *testing.T) {
			example := "modeling/diagram/examples/" + name + ".json"
			if !slices.Contains(registered.Examples, example) {
				t.Fatalf("missing registered stock example %q", example)
			}
			source := requireRegularFile(t, root, example)
			raw, err := os.ReadFile(source)
			if err != nil {
				t.Fatal(err)
			}
			want, err := sourceProcessSemantics(raw)
			if err != nil {
				t.Fatal(err)
			}
			if name == "order" && !reflect.DeepEqual(want, literalOrderSemantics()) {
				t.Fatalf("source oracle disagrees with frozen Order mapping: %+v", want)
			}
			c := catalogChecker(t, root, g, profile, source, raw)
			id, idOK, err := c.stepValidate()
			if err != nil || !idOK || len(c.findings) != 0 {
				t.Fatalf("real CLI validate failed: %v%s", err, listFindings(c.findings))
			}
			parent, err := c.dir("bpmn")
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
			bpmn, present := tree["diagram.bpmn"]
			if !present || bpmn.kind != 'f' {
				t.Fatal("missing actual generated native BPMN XML")
			}
			if err := compareProcessSemantics(bpmn.data, want); err != nil {
				t.Fatal(err)
			}
			if name == "order" {
				if err := compareProcessSemantics(bpmn.data, literalOrderSemantics()); err != nil {
					t.Fatal(err)
				}
				assertBPMNMutationControls(t, c, tree, want)
			}
			if after, err := readTree(out); err != nil || len(treeDiff(tree, after)) != 0 {
				t.Fatalf("pristine generated output changed: %v", err)
			}
			if after, err := os.ReadFile(source); err != nil || !bytes.Equal(raw, after) {
				t.Fatalf("original model changed: %v", err)
			}
			if len(c.findings) != 0 {
				t.Fatalf("CLI contract failed:%s", listFindings(c.findings))
			}
		})
	}
}
