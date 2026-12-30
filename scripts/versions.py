"""Versions of one study (amendment A014). Reads results/tables/ledger/recheck3/version_groups.tsv (groups found by an AI
agent from DOI, title, authors, repository and reported numbers) and gives every record a study id and a role:
  representative                 the record that stands for the study in its stratum
  earlier_version_same_stratum   another version of the same study in the same stratum (the latest version represents it)
  version_in_higher_stratum      the study also has a record in a higher stratum (kept and counted in its own stratum, flagged)
Strata order: main > published_unverified > preprint_or_other > abstract_only > uncertain > excluded.
Articles on the same method that are distinct studies (protocols, successors, extensions) are not merged."""
import pandas as pd
from paths import TABLES
ORDER = {"main": 0, "published_unverified": 1, "preprint_or_other": 2, "abstract_only": 3, "uncertain": 4, "excluded": 5}


def study_roles(side, strata):
    """strata: Series pmid -> stratum as computed by the calling script. Returns frame indexed by pmid: study_id, version_role."""
    g = pd.read_csv(TABLES / "ledger/recheck3/version_groups.tsv", sep="\t", dtype=str)
    g = g[(g.side == side) & (g.group_type == "same_study_versions")].copy()
    g["date"] = pd.to_datetime(g.journal_date.str.extract(r"(\d{4} \w{3}(?: \d{1,2})?)")[0], errors="coerce")
    g["stratum_now"] = g.pmid.map(strata); g = g[g.stratum_now.notna()]
    out = pd.DataFrame({"study_id": "rec_" + strata.index.astype(str), "version_role": "representative"}, index=strata.index)
    for sid, x in g.groupby("study_id"):
        if len(x) < 2: continue
        out.loc[x.pmid, "study_id"] = sid
        best = x.stratum_now.map(ORDER).min()
        for st, y in x.groupby("stratum_now"):
            if ORDER[st] > best: out.loc[y.pmid, "version_role"] = "version_in_higher_stratum"
            if len(y) > 1:
                assert y.date.notna().all(), f"{sid}: dates needed to pick the latest version"
                late = y.sort_values("date").pmid.iloc[-1]
                out.loc[[p for p in y.pmid if p != late], "version_role"] = "earlier_version_same_stratum"
    return out


def representatives(meta, pmids):
    """One record per study among the given records (the aggregate being counted).
    meta: frame indexed by pmid with study_id, stratum, version_role. The representative of a study in an aggregate is its
    record in the highest stratum present there; within a stratum, the one that is not an earlier version.
    Returns (n_studies, index of representative pmids)."""
    m = meta.reindex(pd.Index(pmids).unique()).copy()
    m["_rank"] = m.stratum.map(ORDER).fillna(9); m["_early"] = (m.version_role == "earlier_version_same_stratum").astype(int)
    rep = m.sort_values(["study_id", "_rank", "_early"]).drop_duplicates("study_id").index
    assert len(rep) == m.study_id.nunique()
    return int(m.study_id.nunique()), rep
