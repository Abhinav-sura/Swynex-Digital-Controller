"""Validate source data and generate reproducible Task 1 deliverables."""
import csv
import hashlib
import itertools
import platform
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["case_id", "reset", "enable", "input_a", "input_b", "expected_output"]
BITS = FIELDS[1:5]
OUT = ROOT / "output"
EVIDENCE = ROOT / "evidence"


def read_csv(path, expected_fields):
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != expected_fields:
            raise ValueError(f"{path.name}: unexpected CSV header {reader.fieldnames}")
        rows = list(reader)
        if any(None in row or any(v is None for v in row.values()) for row in rows):
            raise ValueError(f"{path.name}: malformed row")
        return rows


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def evaluate(row):
    # Validate strictly before evaluating. Never replace blank or invalid inputs.
    for key in BITS:
        if row[key] is None or row[key].strip() == "":
            raise ValueError(f"Missing input: {key}")
        if row[key] not in {"0", "1"}:
            raise ValueError(f"Constraint violation: {key}={row[key]!r}; expected 0 or 1")
    reset, enable, a, b = (int(row[key]) for key in BITS)
    return int((not reset) and enable and a and b)


def main():
    OUT.mkdir(exist_ok=True)
    EVIDENCE.mkdir(exist_ok=True)
    original = ROOT / "inputs/practice-data.csv"
    working = ROOT / "work/practice-data-working.csv"
    if original.read_bytes() != working.read_bytes():
        raise ValueError("Working copy differs from supplied source")
    print(f"Python {platform.python_version()}")
    print("Original input SHA-256:", hashlib.sha256(original.read_bytes()).hexdigest())
    print("Original and working copy are byte-for-byte identical.")
    dictionary = read_csv(ROOT / "inputs/data-dictionary.csv", ["field", "example", "meaning_or_unit"])
    if [row["field"] for row in dictionary] != FIELDS:
        raise ValueError("Data dictionary fields do not match source schema")
    rows = read_csv(working, FIELDS)
    if len(rows) != 16 or [r["case_id"] for r in rows] != [f"T{i:02d}" for i in range(1, 17)]:
        raise ValueError("Expected 16 supplied rows with original case IDs T01–T16")
    combos = {tuple(r[k] for k in BITS) for r in rows}
    if combos != set(itertools.product("01", repeat=4)):
        raise ValueError("Truth table does not contain every binary input combination exactly once")
    print("Schema, case identifiers and exhaustive binary combinations verified.")
    results, vector_lines = [], []
    for row in rows:
        observed = str(evaluate(row))
        if row["expected_output"] not in {"0", "1"}:
            raise ValueError(f"{row['case_id']}: invalid expected output")
        status = "PASS" if observed == row["expected_output"] else "FAIL"
        results.append({**row, "observed_output": observed, "pass_fail": status})
        vector_lines.append(" ".join([str(int(row["case_id"][1:])), *(row[k] for k in BITS), row["expected_output"]]))
        print(f"{row['case_id']} R={row['reset']} E={row['enable']} A={row['input_a']} B={row['input_b']} expected={row['expected_output']} observed={observed} {status}")
    write_csv(OUT / "truth_table.csv", FIELDS, rows)
    write_csv(OUT / "all_case_results.csv", FIELDS + ["observed_output", "pass_fail"], results)
    (OUT / "rtl_vectors.txt").write_text("\n".join(vector_lines) + "\n", encoding="utf-8")
    normal = next(r for r in results if r["case_id"] == "T08")
    validation = [dict(test_id="T01", test_case="Normal input",
                       expected=normal["expected_output"], observed=normal["observed_output"],
                       pass_fail=normal["pass_fail"],
                       evidence="evidence/python_validation.log: T08; output/all_case_results.csv: T08")]
    synthetic = read_csv(ROOT / "tests/synthetic-inputs.csv", FIELDS)
    specs = [
        ("SYN_MISSING", "T02", "Missing or empty input", "Missing input: input_a"),
        ("SYN_RANGE", "T03", "Constraint violation", "Constraint violation: input_a='2'; expected 0 or 1"),
    ]
    if [r["case_id"] for r in synthetic] != [s[0] for s in specs]:
        raise ValueError("Unexpected synthetic test IDs")
    for row, (case_id, test_id, name, expected) in zip(synthetic, specs):
        try:
            observed = f"Accepted: output={evaluate(row)}"
        except ValueError as exc:
            observed = str(exc)
        status = "PASS" if observed == expected else "FAIL"
        print(f"{case_id} (synthetic) expected={expected!r} observed={observed!r} {status}")
        validation.append(dict(test_id=test_id, test_case=name, expected=expected,
                               observed=observed, pass_fail=status,
                               evidence=f"evidence/python_validation.log: {case_id}; tests/synthetic-inputs.csv"))
    fields = ["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"]
    template = read_csv(ROOT / "inputs/validation-template.csv", fields)
    if [(r["test_id"], r["test_case"]) for r in template] != [(r["test_id"], r["test_case"]) for r in validation]:
        raise ValueError("Validation template labels have changed")
    write_csv(OUT / "validation-completed.csv", fields, validation)
    passed = sum(r["pass_fail"] == "PASS" for r in results)
    rubric_passed = sum(r["pass_fail"] == "PASS" for r in validation)
    print(f"Supplied truth table: {passed}/{len(results)} PASS")
    print(f"Required validation cases: {rubric_passed}/{len(validation)} PASS (normal case overlaps source T08)")
    print("Python model only; these results are not RTL simulation results.")
    if passed != len(results) or rubric_passed != len(validation):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
