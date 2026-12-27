#!/usr/bin/env python3
"""Fetch Europe PMC full text XML + supplementary files and record checksums.

Usage: python -I scripts/fetch_literature.py PMCID [PMCID ...]
Writes to $RBA3_DATA_ROOT/raw/literature/<PMCID>/ and appends manifests/literature.tsv.
Nested zips are extracted into supp/ (never executed).
"""
import hashlib, os, sys, zipfile, datetime, urllib.request
from pathlib import Path

ROOT = Path(os.environ.get("RBA3_DATA_ROOT", "/data/rba3")) / "raw" / "literature"
MAN = Path(__file__).resolve().parents[1] / "manifests" / "literature.tsv"
API = "https://www.ebi.ac.uk/europepmc/webservices/rest/{}/{}"


def get(url, dest):
    if dest.exists() and dest.stat().st_size > 0:
        return
    with urllib.request.urlopen(url, timeout=600) as r, open(dest, "wb") as f:
        f.write(r.read())


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def extract(z, out):
    with zipfile.ZipFile(z) as zf:
        for m in zf.infolist():
            name = Path(m.filename).name
            if not name or m.is_dir():
                continue
            tgt = out / name
            with zf.open(m) as s, open(tgt, "wb") as d:
                d.write(s.read())
            if name.lower().endswith(".zip"):
                sub = out / (name[:-4])
                sub.mkdir(exist_ok=True)
                try:
                    extract(tgt, sub)
                except zipfile.BadZipFile:
                    pass


def main(ids):
    MAN.parent.mkdir(exist_ok=True)
    new = not MAN.exists()
    with open(MAN, "a") as man:
        if new:
            man.write("pmcid\tfile\tbytes\tsha256\tretrieved\n")
        for pmc in ids:
            d = ROOT / pmc
            (d / "supp").mkdir(parents=True, exist_ok=True)
            for kind, fn in [("fullTextXML", "fulltext.xml"), ("supplementaryFiles", "supp.zip")]:
                try:
                    get(API.format(pmc, kind), d / fn)
                except Exception as e:  # recorded, not fatal
                    print(pmc, kind, "FAILED", e, file=sys.stderr)
            if (d / "supp.zip").exists():
                try:
                    extract(d / "supp.zip", d / "supp")
                except zipfile.BadZipFile:
                    print(pmc, "supp.zip not a zip", file=sys.stderr)
            today = datetime.date.today().isoformat()
            for p in sorted(d.rglob("*")):
                if p.is_file():
                    man.write(f"{pmc}\t{p.relative_to(ROOT)}\t{p.stat().st_size}\t{sha(p)}\t{today}\n")
            print(pmc, "ok", len(list((d / 'supp').rglob('*'))), "supp files")


if __name__ == "__main__":
    main(sys.argv[1:])
