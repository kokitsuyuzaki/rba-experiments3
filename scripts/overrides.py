"""Corrections from the audit of released code (fourth check), applied to the resolved ledgers.
File: results/tables/ledger/recheck4/code_audit_overrides.tsv (table, pmid, row_key, field, mode replace|append, value, scope).
The value before the correction is kept in <field>_before_code_audit for replaced fields that existed."""
import pandas as pd
from paths import TABLES


def apply(df, table, pmid_col, row_col):
    o = pd.read_csv(TABLES / "ledger/recheck4/code_audit_overrides.tsv", sep="\t", dtype=str); o = o[o.table == table]
    df = df.copy(); df["code_audited"] = False
    for r in o.itertuples():
        m = (df[pmid_col].astype(str) == r.pmid) & ((df[row_col].astype(str) == r.row_key) if row_col else True)
        assert m.sum() == 1, (table, r.pmid, r.row_key, int(m.sum()))
        if r.field not in df.columns: df[r.field] = None
        elif r.mode == "replace":
            b = f"{r.field}_before_code_audit"
            if b not in df.columns: df[b] = None
            df.loc[m, b] = df.loc[m, r.field]
        cur = df.loc[m, r.field].fillna("").iloc[0]
        df.loc[m, r.field] = (cur + r.value if cur else r.value.lstrip(" |")) if r.mode == "append" else r.value
        df.loc[m, "code_audited"] = True
    return df
