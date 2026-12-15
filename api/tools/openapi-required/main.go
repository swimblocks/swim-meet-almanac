// Command openapi-required marks in the OpenAPI document which fields are required, from the
// protos' AEP field behaviors, which protoc-gen-connect-openapi does not read: it reads only
// google.api.field_behavior.
//
//	openapi-required api.binpb almanac.openapi.yaml
//
// It reads the protos from a descriptor set (buf build -o), and rewrites the document in
// place:
//
//   - a message's schema lists its REQUIRED fields under `required`;
//   - a query parameter is required only if its field and every field it is nested in are
//     REQUIRED, so `request_id.key` is optional when `request_id` is;
//   - a request body taken from one field (`body: "refresh"`) is required if that field is;
//   - a request body that is the request message less its URL fields (`body: "*"`), written
//     inline, lists the message's REQUIRED fields it has.
//
// A field is REQUIRED if (aep.api.field_info).field_behavior or (google.api.field_behavior)
// says so. A stopgap until the org's shared OpenAPI post-processor does this for every API.
package main

import (
	"bytes"
	"fmt"
	"os"
	"slices"
	"strings"

	aepapi "buf.build/gen/go/aep/api/protocolbuffers/go/aep/api"
	"go.yaml.in/yaml/v3"
	"google.golang.org/genproto/googleapis/api/annotations"
	"google.golang.org/protobuf/proto"
	"google.golang.org/protobuf/reflect/protodesc"
	"google.golang.org/protobuf/reflect/protoreflect"
	"google.golang.org/protobuf/reflect/protoregistry"
	"google.golang.org/protobuf/types/descriptorpb"
)

func main() {
	if len(os.Args) != 3 {
		fmt.Fprintln(os.Stderr, "usage: openapi-required DESCRIPTOR_SET OPENAPI_YAML")
		os.Exit(2)
	}
	if err := run(os.Args[1], os.Args[2]); err != nil {
		fmt.Fprintln(os.Stderr, "openapi-required:", err)
		os.Exit(1)
	}
}

func run(descriptorSetPath, openAPIPath string) error {
	files, err := loadFiles(descriptorSetPath)
	if err != nil {
		return err
	}
	b, err := os.ReadFile(openAPIPath)
	if err != nil {
		return err
	}
	var doc yaml.Node
	if err := yaml.Unmarshal(b, &doc); err != nil {
		return fmt.Errorf("%s: %w", openAPIPath, err)
	}
	root := doc.Content[0]

	if schemas := get(get(root, "components"), "schemas"); schemas != nil {
		for i := 0; i < len(schemas.Content); i += 2 {
			name, schema := schemas.Content[i].Value, schemas.Content[i+1]
			desc, err := files.FindDescriptorByName(protoreflect.FullName(name))
			if err != nil {
				continue // Not a message, such as a schema from openapi_base.yaml.
			}
			if md, ok := desc.(protoreflect.MessageDescriptor); ok {
				markSchema(schema, md)
			}
		}
	}

	if paths := get(root, "paths"); paths != nil {
		for i := 1; i < len(paths.Content); i += 2 {
			item := paths.Content[i]
			for j := 1; j < len(item.Content); j += 2 {
				if err := markOperation(item.Content[j], files); err != nil {
					return fmt.Errorf("%s %s: %w", paths.Content[i-1].Value, item.Content[j-1].Value, err)
				}
			}
		}
	}

	var out bytes.Buffer
	enc := yaml.NewEncoder(&out)
	enc.SetIndent(2)
	if err := enc.Encode(&doc); err != nil {
		return err
	}
	return os.WriteFile(openAPIPath, out.Bytes(), 0o644)
}

// loadFiles reads a descriptor set, resolving the AEP and google.api options it uses.
func loadFiles(path string) (*protoregistry.Files, error) {
	b, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	var set descriptorpb.FileDescriptorSet
	if err := proto.Unmarshal(b, &set); err != nil {
		return nil, fmt.Errorf("%s: %w", path, err)
	}
	return protodesc.NewFiles(&set)
}

// isRequired reports whether a field's AEP or google.api field behavior is REQUIRED.
func isRequired(fd protoreflect.FieldDescriptor) bool {
	opts := fd.Options()
	if info, ok := proto.GetExtension(opts, aepapi.E_FieldInfo).(*aepapi.FieldInfo); ok &&
		slices.Contains(info.GetFieldBehavior(), aepapi.FieldBehavior_FIELD_BEHAVIOR_REQUIRED) {
		return true
	}
	behaviors, _ := proto.GetExtension(opts, annotations.E_FieldBehavior).([]annotations.FieldBehavior)
	return slices.Contains(behaviors, annotations.FieldBehavior_REQUIRED)
}

// markSchema sets a message schema's `required` to its REQUIRED fields, in field order,
// before `additionalProperties` as protoc-gen-connect-openapi places it.
func markSchema(schema *yaml.Node, md protoreflect.MessageDescriptor) {
	props := get(schema, "properties")
	if props == nil {
		return
	}
	var names []string
	for i := 0; i < md.Fields().Len(); i++ {
		fd := md.Fields().Get(i)
		if isRequired(fd) && get(props, string(fd.Name())) != nil {
			names = append(names, string(fd.Name()))
		}
	}
	if len(names) == 0 {
		return
	}
	list := &yaml.Node{Kind: yaml.SequenceNode, Tag: "!!seq"}
	for _, n := range names {
		list.Content = append(list.Content, str(n))
	}
	if existing := get(schema, "required"); existing != nil {
		*existing = *list
		return
	}
	at := len(schema.Content)
	for i := 0; i < len(schema.Content); i += 2 {
		if schema.Content[i].Value == "additionalProperties" {
			at = i
			break
		}
	}
	schema.Content = slices.Insert(schema.Content, at, str("required"), list)
}

// markOperation sets which query parameters and request body an operation requires, from
// the request message of the method its operationId names.
func markOperation(op *yaml.Node, files *protoregistry.Files) error {
	id := get(op, "operationId")
	if id == nil {
		return nil
	}
	desc, err := files.FindDescriptorByName(protoreflect.FullName(id.Value))
	if err != nil {
		return nil // Not a method, so not generated from the protos.
	}
	method, ok := desc.(protoreflect.MethodDescriptor)
	if !ok {
		return nil
	}
	input := method.Input()

	if params := get(op, "parameters"); params != nil {
		for _, p := range params.Content {
			if in := get(p, "in"); in == nil || in.Value != "query" {
				continue
			}
			name := get(p, "name").Value
			required, err := pathRequired(input, name)
			if err != nil {
				return err
			}
			setBool(p, "required", required, "schema")
		}
	}

	if body := get(op, "requestBody"); body != nil {
		rule, _ := proto.GetExtension(method.Options(), annotations.E_Http).(*annotations.HttpRule)
		if field := rule.GetBody(); field == "*" {
			// With fields in the URL, the body is the request message inline, less those
			// fields; markSchema lists only the properties it has.
			content := get(body, "content")
			for i := 1; content != nil && i < len(content.Content); i += 2 {
				if schema := get(content.Content[i], "schema"); get(schema, "$ref") == nil {
					markSchema(schema, input)
				}
			}
		} else if field != "" {
			required, err := pathRequired(input, field)
			if err != nil {
				return err
			}
			setBool(body, "required", required, "content")
		}
	}
	return nil
}

// pathRequired reports whether a dotted field path, such as `request_id.key`, is REQUIRED
// at every step from the message.
func pathRequired(md protoreflect.MessageDescriptor, path string) (bool, error) {
	for _, name := range strings.Split(path, ".") {
		if md == nil {
			return false, fmt.Errorf("%s: not a field path", path)
		}
		fd := md.Fields().ByName(protoreflect.Name(name))
		if fd == nil {
			return false, fmt.Errorf("%s: no field %s in %s", path, name, md.FullName())
		}
		if !isRequired(fd) {
			return false, nil
		}
		md = fd.Message()
	}
	return true, nil
}

// setBool sets key to true, inserted before the key `before` if absent, or removes it when
// false, OpenAPI's default.
func setBool(m *yaml.Node, key string, value bool, before string) {
	for i := 0; i < len(m.Content); i += 2 {
		if m.Content[i].Value == key {
			if value {
				m.Content[i+1] = &yaml.Node{Kind: yaml.ScalarNode, Tag: "!!bool", Value: "true"}
			} else {
				m.Content = slices.Delete(m.Content, i, i+2)
			}
			return
		}
	}
	if !value {
		return
	}
	at := len(m.Content)
	for i := 0; i < len(m.Content); i += 2 {
		if m.Content[i].Value == before {
			at = i
			break
		}
	}
	m.Content = slices.Insert(m.Content, at, str(key),
		&yaml.Node{Kind: yaml.ScalarNode, Tag: "!!bool", Value: "true"})
}

// get returns the value of key in a mapping node, or nil.
func get(m *yaml.Node, key string) *yaml.Node {
	if m == nil || m.Kind != yaml.MappingNode {
		return nil
	}
	for i := 0; i < len(m.Content); i += 2 {
		if m.Content[i].Value == key {
			return m.Content[i+1]
		}
	}
	return nil
}

func str(s string) *yaml.Node {
	return &yaml.Node{Kind: yaml.ScalarNode, Tag: "!!str", Value: s}
}
