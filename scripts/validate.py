"""Check that the YAML rulesets follow the schema and have unique ids."""
import json
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schema" / "ruleset.schema.json").read_text())
RULE = SCHEMA["$defs"]["rule"]
TRANSITION = RULE["properties"]["transition"]
PRINCIPLES = json.loads(
    (ROOT / "schema" / "principles.schema.json").read_text())
PRINCIPLE = PRINCIPLES["$defs"]["principle"]


def rule_errors(rule):
    """Return the errors of a single rule."""
    props = RULE["properties"]
    errors = [f"missing field: {k}" for k in RULE["required"] if k not in rule]
    errors += [f"unknown field: {k}" for k in rule if k not in props]
    for key in ("scope", "metric", "operator", "severity", "applies_to"):
        if key in rule and rule[key] not in props[key]["enum"]:
            errors.append(f"invalid {key}: {rule[key]!r}")
    if "transition" in rule:
        errors += transition_errors(rule["transition"])
    return errors


def transition_errors(transition):
    """Return the errors of the grace period of a rule."""
    if not isinstance(transition, dict):
        return ["transition must be a mapping"]
    known = TRANSITION["properties"]
    errors = [f"transition: missing field: {k}"
              for k in TRANSITION["required"] if k not in transition]
    errors += [f"transition: unknown field: {k}" for k in transition
               if k not in known]
    if "until" in transition and not is_iso_date(transition["until"]):
        errors.append("transition: until must be a quoted YYYY-MM-DD date")
    return errors


def is_iso_date(value):
    """True when value is a string holding a valid YYYY-MM-DD date."""
    if not isinstance(value, str):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def ruleset_errors(path, seen):
    """Return the errors of a ruleset file."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    errors = [f"missing field: {k}" for k in SCHEMA["required"]
              if k not in data]
    for rule in data.get("rules", []):
        rid = rule.get("id", "?")
        errors += [f"{rid}: {e}" for e in rule_errors(rule)]
        if rid in seen:
            errors.append(f"{rid}: duplicate id (also in {seen[rid]})")
        seen[rid] = path.name
    return errors


def principle_errors(path, seen):
    """Return the errors of a design principles file."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    errors = [f"missing field: {k}" for k in PRINCIPLES["required"]
              if k not in data]
    props = PRINCIPLE["properties"]
    for item in data.get("principles", []):
        pid = item.get("id", "?")
        errors += [f"{pid}: missing field: {k}"
                   for k in PRINCIPLE["required"] if k not in item]
        errors += [f"{pid}: unknown field: {k}" for k in item
                   if k not in props]
        if pid in seen:
            errors.append(f"{pid}: duplicate id (also in {seen[pid]})")
        seen[pid] = path.name
        errors += [f"{pid}: measured_by names unknown rule {rid}"
                   for rid in item.get("measured_by", []) if rid not in seen]
    return errors


def report(path, errors):
    """Print the outcome for one file; return True when it failed."""
    print(f"{path.name}: {'OK' if not errors else 'ERRORS'}")
    for err in errors:
        print(f"  - {err}")
    return bool(errors)


def main():
    """Validate every ruleset in rules/ and every file in principles/."""
    seen, failed = {}, False
    for path in sorted((ROOT / "rules").glob("*.yaml")):
        failed = report(path, ruleset_errors(path, seen)) or failed
    for path in sorted((ROOT / "principles").glob("*.yaml")):
        failed = report(path, principle_errors(path, seen)) or failed
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
