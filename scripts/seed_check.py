#!/usr/bin/env python3
"""Seed ledger check (instruction §2.2) + versioned TSV export.

Usage: python3 scripts/seed_check.py <instruction.md> [--export seed/v1]

The pasted instruction arrived with TAB separators converted to exactly four
spaces. If the block contains no TAB, rows are normalised by replacing each
run of exactly 4 spaces with a TAB (recorded in seed/normalisation_log.tsv).
The raw file is never modified. Existing exports are never overwritten.
"""
import csv, io, sys, string, hashlib, json, re
from collections import Counter
from pathlib import Path

src = Path(sys.argv[1])
raw_bytes = src.read_bytes()
text = raw_bytes.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
lines = text.split("\n")
normalised = []

def rows(tag):
    lo, hi = tag + "_BEGIN", tag + "_END"
    assert lines.count(lo) == lines.count(hi) == 1
    block = lines[lines.index(lo)+1:lines.index(hi)]
    if not any("\t" in l for l in block):
        assert not any("     " in l for l in block), "ambiguous whitespace (>=5 spaces)"
        block = [l.replace("    ", "\t") for l in block]
        normalised.append(tag)
    raw = "\n".join(block)
    data = list(csv.DictReader(io.StringIO(raw), delimiter="\t"))
    assert all(None not in row and None not in row.values() for row in data)
    return data, raw

(cases, cases_raw), (methods, methods_raw) = rows("RBA3_CASES"), rows("RBA4_SEED")
core = [r for r in cases if r["record_id"] != "R185"]
assert len(cases) == len({r["record_id"] for r in cases}) == 21
assert len(core) == 20 and len({r["study_id"] for r in core}) == 19
assert len(methods) == len({m["id"] for m in methods}) == 194
assert Counter(m["scope"] for m in methods) == {"CCI":166, "related":28}
assert Counter(m["initial_status"] for m in methods) == {"要素比較":31,"関連比較":10,"未判定":153}
features = []
for m in methods:
    cc = m["comparison_codes"].replace("-", "")
    assert set(cc) <= set(m["codes"]) <= set(string.ascii_uppercase)
    for code in m["codes"]:
        prior = m["initial_status"] if code in cc else "未判定"
        features.append((m["id"]+"-"+code, m["id"], code, prior))
assert len(features) == len({f[0] for f in features}) == 433
assert {f[2] for f in features} == set(string.ascii_uppercase)
assert Counter(f[3] for f in features) == {"要素比較":37,"関連比較":11,"未判定":385}
print(len(cases), len(methods), len(features))

if "--export" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--export")+1])
    if out.exists():
        print(f"export dir {out} exists; not overwriting", file=sys.stderr)
        sys.exit(0)
    out.mkdir(parents=True)
    sha = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()
    def norm_doi(x):
        return "https://doi.org/" + x if x.startswith("10.") else x
    def write(name, header, rws):
        buf = io.StringIO()
        w = csv.writer(buf, delimiter="\t", lineterminator="\n")
        w.writerow(header); w.writerows(rws)
        (out/name).write_text(buf.getvalue(), encoding="utf-8")
        return sha(buf.getvalue())
    h = {}
    ch = list(cases[0].keys())
    h["cases.tsv"] = write("cases.tsv", ch + ["prior_screening_hint", "current_verdict"],
                           [[r[k] for k in ch] + [r["screening_hint"], "unverified"] for r in cases])
    mh = list(methods[0].keys())
    h["methods.tsv"] = write("methods.tsv", mh + ["url", "current_status"],
                             [[m[k] for k in mh] + [norm_doi(m["doi_or_url"]), "unverified"] for m in methods])
    h["features.tsv"] = write("features.tsv", ["feature_id", "method_id", "code", "prior_status", "current_status"],
                              [list(f) + ["unverified"] for f in features])
    manifest = {"source": str(src), "source_sha256": sha(raw_bytes),
                "cases_block_sha256": sha(cases_raw), "methods_block_sha256": sha(methods_raw),
                "normalised_blocks": normalised,
                "normalisation": "4-space runs -> TAB (paste converted TABs to spaces)",
                "exports_sha256": h, "counts": [len(cases), len(methods), len(features)]}
    (out/"manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print("exported", out)
