#!/usr/bin/env python3
"""Print a compact per-module surefire summary plus one line per skipped test.

Runs after the Maven build so the test totals and the skip report are the
last lines of the CI log.
"""
import glob
import os
import xml.etree.ElementTree as ET

modules = {}
skipped = []
for path in sorted(glob.glob("**/target/surefire-reports/TEST-*.xml", recursive=True)):
    module = path.split("/target/surefire-reports/")[0]
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        continue
    t = modules.setdefault(module, [0, 0, 0, 0])
    t[0] += int(root.get("tests", 0))
    t[1] += int(root.get("failures", 0))
    t[2] += int(root.get("errors", 0))
    t[3] += int(root.get("skipped", 0))
    for case in root.iter("testcase"):
        sk = case.find("skipped")
        if sk is not None:
            reason = (sk.get("message") or (sk.text or "")).strip().splitlines()
            reason = reason[0] if reason else "no reason given by runner"
            skipped.append(f"{case.get('classname')}.{case.get('name')} -- {reason}")

print("=" * 72)
print("SEAL TEST REPORT (surefire)")
tot = [0, 0, 0, 0]
for module, (r, f, e, s) in sorted(modules.items()):
    print(f"{module}: Tests run: {r}, Failures: {f}, Errors: {e}, Skipped: {s}, Passed: {r - f - e - s}")
    tot = [a + b for a, b in zip(tot, (r, f, e, s))]
r, f, e, s = tot
print(f"TOTAL: Tests run: {r}, Failures: {f}, Errors: {e}, Skipped: {s}, Passed: {r - f - e - s}")
print(f"SKIPPED TESTS ({len(skipped)}):")
for line in skipped:
    print(f"SKIPPED {line}")
print("=" * 72)
