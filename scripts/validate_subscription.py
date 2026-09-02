#!/usr/bin/env python3
"""Check routing invariants without printing subscription contents or secrets."""
import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED = (
    "GEOSITE,cn,DIRECT",
    "GEOIP,cn,DIRECT",
    "MATCH,",
)


def validate(text):
    rules = re.findall(r"^\s*-\s+(.+?)\s*$", text, re.MULTILINE)
    checks = {
        "rule_mode": bool(re.search(r"^\s*mode:\s*rule\s*$", text, re.MULTILINE)),
        "mainland_domain_direct": REQUIRED[0] in text,
        "mainland_ip_direct": REQUIRED[1] in text,
        "foreign_fallback": any(rule.startswith("MATCH,") for rule in rules),
        "fallback_is_last_rule": next((rule for rule in reversed(rules) if rule.startswith("MATCH,")), "") == (rules[-1] if rules else ""),
        "rules_not_empty": "rules: []" not in text,
    }
    # Credentials are expected in a private subscription, but never echo values.
    checks["contains_credential_fields"] = bool(re.search(r"^\s*(uuid|password):\s*\S+", text, re.MULTILINE))
    return checks


def main():
    parser = argparse.ArgumentParser(description="Validate CrossCloud subscription routing")
    parser.add_argument("path", nargs="?", help="YAML file; reads stdin when omitted")
    args = parser.parse_args()
    text = Path(args.path).read_text(encoding="utf-8") if args.path else sys.stdin.read()
    checks = validate(text)
    result = {"ok": all(checks[key] for key in checks if key != "contains_credential_fields"), "checks": checks}
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
