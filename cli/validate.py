#!/usr/bin/env python3
"""Validate the tribunl-spec repository.

Checks, using only the Python standard library:
  1. Every rubric JSON in schemas/ validates against spec/rubric.schema.json.
     The meta-schema checks are implemented here directly; this script does
     not depend on the `jsonschema` package.
  2. Per rubric, the check ids in the check definitions match the check ids
     in the checks fragment, in order, and each rubric has a pass fixture
     that satisfies all its checks and a reject fixture that fails at least
     one named check (schemas/examples/).
  3. spec/verdict-bundle.json is valid JSON and documents the bundle fields
     the live system produces.

Usage: python cli/validate.py [--root PATH]
Exit code 0 when everything passes, 1 with a message naming the failing
file and reason when anything does not.
"""

import argparse
import json
import re
import sys
from pathlib import Path

BUNDLE_FIELDS = [
    "jobId",
    "acpContract",
    "chainId",
    "evaluator",
    "rubricVersion",
    "verdict",
    "checks",
    "toolOutputs",
    "attestationQuoteHash",
    "evidenceHash",
    "judgedAt",
    "wouldBeFeeUsd",
]

META_SCHEMA_KEYS = ["$schema", "$id", "title", "type", "properties", "required"]


def _type_matches(value, type_name):
    if type_name == "string":
        return isinstance(value, str)
    if type_name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if type_name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if type_name == "boolean":
        return isinstance(value, bool)
    if type_name == "array":
        return isinstance(value, list)
    if type_name == "object":
        return isinstance(value, dict)
    if type_name == "null":
        return value is None
    return False


def validate(instance, schema, path, errors):
    """Small JSON Schema check. Supports type, const, enum, properties,
    required, additionalProperties, items, minItems, maxItems, minLength,
    pattern, and minimum. Anything else in the schema is ignored."""
    if not isinstance(schema, dict):
        return
    if "type" in schema:
        wanted = schema["type"]
        wanted = [wanted] if isinstance(wanted, str) else wanted
        if not any(_type_matches(instance, name) for name in wanted):
            errors.append(
                "%s: expected type %s, got %s"
                % (path, wanted, type(instance).__name__)
            )
            return
    if "const" in schema:
        if instance != schema["const"]:
            errors.append(
                "%s: expected const %r, got %r" % (path, schema["const"], instance)
            )
            return
    if "enum" in schema:
        if not any(instance == choice for choice in schema["enum"]):
            errors.append(
                "%s: value %r is not in enum %r" % (path, instance, schema["enum"])
            )
            return
    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(
                "%s: string shorter than minLength %d"
                % (path, schema["minLength"])
            )
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            errors.append(
                "%s: string %r does not match pattern %r"
                % (path, instance, schema["pattern"])
            )
    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(
                "%s: value %r is below minimum %r"
                % (path, instance, schema["minimum"])
            )
    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(
                "%s: array has %d items, fewer than minItems %d"
                % (path, len(instance), schema["minItems"])
            )
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(
                "%s: array has %d items, more than maxItems %d"
                % (path, len(instance), schema["maxItems"])
            )
        if "items" in schema:
            for index, item in enumerate(instance):
                validate(item, schema["items"], "%s[%d]" % (path, index), errors)
    if isinstance(instance, dict):
        if "required" in schema:
            for key in schema["required"]:
                if key not in instance:
                    errors.append("%s: missing required key %r" % (path, key))
        if "properties" in schema:
            for key, subschema in schema["properties"].items():
                if key in instance:
                    validate(instance[key], subschema, "%s.%s" % (path, key), errors)
        if schema.get("additionalProperties") is False and "properties" in schema:
            allowed = set(schema["properties"].keys())
            for key in instance:
                if key not in allowed:
                    errors.append("%s: unexpected key %r" % (path, key))


def load_json(path, errors):
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError) as exc:
        errors.append("%s: cannot parse JSON: %s" % (path, exc))
        return None


def check_rubric(path, meta_schema, errors):
    """Meta-schema validation plus the semantic checks JSON Schema cannot
    express. Returns (rubric_id, rubric_version, check_ids, weights) or
    None when the file is unusable."""
    data = load_json(path, errors)
    if data is None:
        return None
    before = len(errors)
    validate(data, meta_schema, str(path), errors)
    if len(errors) > before:
        return None
    props = data["properties"]
    rubric_id = props["rubricId"]["const"]
    rubric_version = props["rubricVersion"]["const"]
    definitions = props["checkDefinitions"]["const"]
    check_ids = [entry["id"] for entry in definitions]
    if len(check_ids) != 5 or len(set(check_ids)) != 5:
        errors.append(
            "%s: checkDefinitions must list exactly 5 distinct check ids, got %r"
            % (path, check_ids)
        )
        return None
    checks_enum = props["checks"]["items"]["properties"]["id"]["enum"]
    if checks_enum != check_ids:
        errors.append(
            "%s: checks ids %r do not match checkDefinitions ids %r in order"
            % (path, checks_enum, check_ids)
        )
        return None
    verdict_enum = props["verdict"]["enum"]
    if verdict_enum != ["complete", "reject"]:
        errors.append(
            "%s: verdict enum must be [complete, reject], got %r"
            % (path, verdict_enum)
        )
        return None
    weights = {}
    for entry in definitions:
        if "weight" in entry:
            weights[entry["id"]] = entry["weight"]
    return rubric_id, rubric_version, check_ids, weights


def check_fixture(path, rubric_id, rubric_version, check_ids, weights,
                  want_verdict, errors):
    """A fixture must name its rubric and version, list the rubric's five
    checks in order with non-empty details, and match its verdict: a pass
    fixture satisfies every check, a reject fixture fails at least one
    named check. A score, when present, must equal the sum of the weights
    of the checks that passed."""
    data = load_json(path, errors)
    if data is None:
        return False
    label = str(path)
    ok = True
    if data.get("rubricId") != rubric_id:
        errors.append(
            "%s: rubricId %r does not match rubric %r"
            % (label, data.get("rubricId"), rubric_id)
        )
        ok = False
    if data.get("rubricVersion") != rubric_version:
        errors.append(
            "%s: rubricVersion %r does not match rubric %r"
            % (label, data.get("rubricVersion"), rubric_version)
        )
        ok = False
    if data.get("verdict") != want_verdict:
        errors.append(
            "%s: verdict %r, expected %r"
            % (label, data.get("verdict"), want_verdict)
        )
        ok = False
    checks = data.get("checks")
    if not isinstance(checks, list) or len(checks) != 5:
        errors.append("%s: checks must be a list of exactly 5 entries" % label)
        return False
    got_ids = [entry.get("id") for entry in checks]
    if got_ids != check_ids:
        errors.append(
            "%s: check ids %r do not match the rubric ids %r in order"
            % (label, got_ids, check_ids)
        )
        ok = False
    results = []
    for entry in checks:
        if entry.get("result") not in ("pass", "fail"):
            errors.append(
                "%s: check %r result must be pass or fail, got %r"
                % (label, entry.get("id"), entry.get("result"))
            )
            ok = False
        if not isinstance(entry.get("detail"), str) or not entry["detail"]:
            errors.append(
                "%s: check %r detail must be a non-empty string"
                % (label, entry.get("id"))
            )
            ok = False
        results.append(entry.get("result"))
    if want_verdict == "complete" and any(result != "pass" for result in results):
        errors.append(
            "%s: pass fixture has a failing check, so it cannot be complete"
            % label
        )
        ok = False
    if want_verdict == "reject" and all(result == "pass" for result in results):
        errors.append(
            "%s: reject fixture passes every check, so it names no failing check"
            % label
        )
        ok = False
    if "score" in data:
        if not weights:
            errors.append(
                "%s: fixture carries a score but the rubric has no weights"
                % label
            )
            ok = False
        else:
            expected = sum(
                weights[entry["id"]]
                for entry in checks
                if entry.get("result") == "pass"
            )
            if data["score"] != expected:
                errors.append(
                    "%s: score %r does not equal the sum of the weights of "
                    "the checks that passed (%r)" % (label, data["score"], expected)
                )
                ok = False
    return ok


def check_bundle_format(path, errors):
    """spec/verdict-bundle.json must be valid JSON and document the bundle
    fields the live system produces."""
    data = load_json(path, errors)
    if data is None:
        return False
    label = str(path)
    ok = True
    for key in META_SCHEMA_KEYS:
        if key not in data:
            errors.append("%s: missing top-level key %r" % (label, key))
            ok = False
    if data.get("type") != "object":
        errors.append("%s: type must be object" % label)
        ok = False
    props = data.get("properties")
    if not isinstance(props, dict):
        errors.append("%s: properties must be an object" % label)
        return False
    for field in BUNDLE_FIELDS:
        if field not in props:
            errors.append("%s: properties is missing bundle field %r" % (label, field))
            ok = False
    required = data.get("required")
    if not isinstance(required, list):
        errors.append("%s: required must be a list" % label)
        return False
    for field in BUNDLE_FIELDS:
        if field not in required:
            errors.append("%s: required is missing bundle field %r" % (label, field))
            ok = False
    return ok


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate the tribunl-spec repository."
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Repository root (default: parent of the cli/ directory).",
    )
    args = parser.parse_args(argv)
    root = Path(args.root) if args.root else Path(__file__).resolve().parent.parent
    errors = []
    checked = 0

    meta_path = root / "spec" / "rubric.schema.json"
    meta_schema = load_json(meta_path, errors)
    if meta_schema is None:
        print("FAIL")
        for error in errors:
            print("  " + error)
        return 1
    for key in META_SCHEMA_KEYS:
        if key not in meta_schema:
            errors.append("%s: meta-schema is missing top-level key %r" % (meta_path, key))
    if errors:
        print("FAIL")
        for error in errors:
            print("  " + error)
        return 1

    schemas_dir = root / "schemas"
    rubric_files = sorted(schemas_dir.glob("*.json"))
    if not rubric_files:
        errors.append("%s: no rubric files found" % schemas_dir)
    for rubric_path in rubric_files:
        result = check_rubric(rubric_path, meta_schema, errors)
        if result is None:
            continue
        rubric_id, rubric_version, check_ids, weights = result
        checked += 1
        print(
            "PASS %s (rubric %s, version %s, checks %s)"
            % (rubric_path.name, rubric_id, rubric_version, ", ".join(check_ids))
        )
        examples_dir = schemas_dir / "examples"
        for want in ("pass", "reject"):
            fixture_path = examples_dir / ("%s-%s.json" % (rubric_id, want))
            if not fixture_path.exists():
                errors.append(
                    "%s: missing %s fixture for rubric %r"
                    % (fixture_path, want, rubric_id)
                )
                continue
            verdict = "complete" if want == "pass" else "reject"
            if check_fixture(
                fixture_path, rubric_id, rubric_version, check_ids, weights,
                verdict, errors,
            ):
                checked += 1
                print("PASS %s (fixture %s, verdict %s)" % (fixture_path.name, want, verdict))

    bundle_path = root / "spec" / "verdict-bundle.json"
    if check_bundle_format(bundle_path, errors):
        checked += 1
        print("PASS spec/verdict-bundle.json (bundle format, %d fields)" % len(BUNDLE_FIELDS))

    if errors:
        print("FAIL: %d problem(s)" % len(errors))
        for error in errors:
            print("  " + error)
        return 1
    print("OK: %d file(s) checked, all valid" % checked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
