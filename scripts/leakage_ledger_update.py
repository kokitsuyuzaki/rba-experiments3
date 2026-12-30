#!/usr/bin/env python3
"""Route D of the dependence ledger, split into separate facts (A013, post hoc).
Being listed in a database, one list being specified for all methods, and explicit addition of the evaluated pairs
are recorded as separate rows; reuse for training is route A. Source: ledger/recheck2/leakage_routeD_audit.tsv.
Idempotent: rows of route D* are rebuilt from the audit file each time."""
import os as _os; _REPO = _os.environ.get("RBA3_REPO", "/home/ubuntu/rba-experiments3"); _DATA = _os.environ.get("RBA3_DATA_ROOT", "/data/rba3")  # configurable roots
import pandas as pd
R = f"{_REPO}/results/tables"
L = pd.read_csv(f"{R}/leakage_ledger.tsv", sep="\t", dtype=str); A = pd.read_csv(f"{R}/ledger/recheck2/leakage_routeD_audit.tsv", sep="\t", dtype=str)
keep = L[~L.exposure_route.str.startswith("D")].copy()
ITEM = {"D1_listed": "D_listed", "D2_common_list": "D_common", "D3_explicit_addition": "D_added"}
ST = {"confirmed": "confirmed", "not_confirmed": "unresolved", "ruled_out": "unresolved"}   # no comparison code is released: absence in the text is not proof of absence
meta = L.drop_duplicates("paper_id").set_index("paper_id")[["panel", "evaluation_unit", "n_units", "n_pos"]]
rows = []
for r in A[A.item.isin(ITEM)].itertuples():
    note = r.note if isinstance(r.note, str) else ""
    if r.status == "ruled_out": note = ("not found in the text; all evaluated pairs are already in the stated list; no comparison code released. " + note).strip()
    rows.append(dict(paper_id=r.paper_id, panel=meta.loc[r.paper_id, "panel"], evaluation_unit="same", n_units=meta.loc[r.paper_id, "n_units"], n_pos=meta.loc[r.paper_id, "n_pos"],
                     exposure_route=ITEM[r.item], status=ST[r.status], evidence=(f"{r.counts}; " if isinstance(r.counts, str) else "") + (r.evidence_quote if isinstance(r.evidence_quote, str) else ""),
                     evidence_location=r.evidence_location, note=note))
out = pd.concat([keep, pd.DataFrame(rows)], ignore_index=True)
# label identity and training reuse: unresolved unless supported
for r in A[A.item == "label_identity_with_CellCall_TableS3"].itertuples():
    m = (out.paper_id == r.paper_id) & (out.exposure_route == "B")
    if m.any(): out.loc[m, "note"] = f"identity of the labels with CellCall Table S3: {r.status.replace('_', ' ')} ({r.counts})"
m = (out.paper_id == "TFActProfiler2026") & (out.exposure_route == "B")
out.loc[m, "status"] = "unresolved"   # same dataset and cited prior work, but the label file is not released: a common source of the labels is not established
order = {"A": 0, "B": 1, "C": 2, "D_listed": 3, "D_common": 4, "D_added": 5}
out["o"] = out.exposure_route.map(order); out["p"] = out.paper_id.map({"CellCall2021": 0, "DeepCCI2023": 1, "TFActProfiler2026": 2})
out = out.sort_values(["p", "o"]).drop(columns=["o", "p"])
out.to_csv(f"{R}/leakage_ledger.tsv", sep="\t", index=False)
print(out[["paper_id", "exposure_route", "status"]].pivot(index="paper_id", columns="exposure_route", values="status").to_string())
